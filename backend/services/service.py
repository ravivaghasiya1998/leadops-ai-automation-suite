import hashlib
import hmac
import secrets
from datetime import timedelta
from uuid import uuid4

from fastapi import HTTPException
from sqlalchemy import delete, func, select
from sqlalchemy.orm import Session

from config import settings
from data.seed import get_seed_leads
from database import session_scope
from models.model import ActivityItem, Base, Lead, User, UserSession, WorkflowRun, utc_now


ICP_INDUSTRIES = {"saas", "ecommerce", "logistics", "manufacturing", "healthtech"}
TARGET_REGIONS = {"Germany", "Netherlands", "United Kingdom", "United States"}


class LeadNotFoundError(Exception):
    pass


class AuthError(Exception):
    pass


def isoformat(value) -> str:
    if value is None:
        return ""
    return value.isoformat().replace("+00:00", "Z")


def serialize_user(user: User) -> dict:
    return {
        "id": user.id,
        "email": user.email,
        "full_name": user.full_name,
        "created_at": isoformat(user.created_at),
    }


def serialize_activity(item: ActivityItem) -> dict:
    return {
        "timestamp": isoformat(item.timestamp),
        "category": item.category,
        "message": item.message,
        "lead_id": item.lead_id,
    }


def serialize_lead(lead: Lead) -> dict:
    return {
        "id": lead.id,
        "name": lead.name,
        "role": lead.role,
        "company": lead.company,
        "industry": lead.industry,
        "team_size": lead.team_size,
        "region": lead.region,
        "email": lead.email,
        "source": lead.source,
        "need": lead.need,
        "pain_points": lead.pain_points or [],
        "budget_band": lead.budget_band,
        "engagement_score": lead.engagement_score,
        "last_activity_days": lead.last_activity_days,
        "requested_demo": lead.requested_demo,
        "data_readiness": lead.data_readiness,
        "annual_contract_value": lead.annual_contract_value,
        "status": lead.status,
        "owner": lead.owner,
        "created_at": lead.created_at,
        "qualification": lead.qualification or {},
        "outreach": lead.outreach or {},
        "crm_sync": lead.crm_sync or {},
    }


def serialize_workflow(workflow: WorkflowRun) -> dict:
    return {
        "id": workflow.id,
        "started_at": isoformat(workflow.started_at),
        "trigger": workflow.trigger,
        "processed_count": workflow.processed_count,
        "qualified_count": workflow.qualified_count,
        "nurtured_count": workflow.nurtured_count,
        "synced_count": workflow.synced_count,
        "notes": workflow.notes or [],
    }


def _budget_score(budget_band: str) -> int:
    return {"high": 24, "medium": 14, "low": 6}.get(budget_band, 4)


def _readiness_score(data_readiness: str) -> int:
    return {"high": 20, "medium": 10, "low": 2}.get(data_readiness, 0)


def _engagement_score(value: int) -> int:
    return max(0, min(20, round(value / 5)))


def _company_score(team_size: int) -> int:
    if 30 <= team_size <= 400:
        return 14
    if team_size > 400:
        return 11
    return 6


def _urgency_score(need: str, requested_demo: bool, last_activity_days: int) -> tuple[int, list[str]]:
    reasons = []
    urgency = 0
    normalized = need.lower()
    urgent_terms = ["this quarter", "asap", "urgent", "reduce manual", "need", "this month"]

    if requested_demo:
        urgency += 8
        reasons.append("Requested a product demo")

    if any(term in normalized for term in urgent_terms):
        urgency += 8
        reasons.append("Need statement indicates current buying urgency")

    if last_activity_days <= 2:
        urgency += 6
        reasons.append("Recent activity indicates active evaluation")

    return urgency, reasons


def qualify_lead(lead: dict) -> dict:
    score = 0
    reasons = []

    if lead["industry"] in ICP_INDUSTRIES:
        score += 12
        reasons.append("Industry fits the target customer profile")

    if lead["region"] in TARGET_REGIONS:
        score += 6
        reasons.append("Region is supported by the operating model")

    company_component = _company_score(lead["team_size"])
    score += company_component
    reasons.append(f"Company size contributes {company_component} ICP points")

    budget_component = _budget_score(lead["budget_band"])
    score += budget_component
    reasons.append(f"Budget band contributes {budget_component} buying-power points")

    readiness_component = _readiness_score(lead["data_readiness"])
    score += readiness_component
    reasons.append(f"Data readiness contributes {readiness_component} implementation points")

    engagement_component = _engagement_score(lead["engagement_score"])
    score += engagement_component
    reasons.append(f"Engagement contributes {engagement_component} intent points")

    urgency_component, urgency_reasons = _urgency_score(
        lead["need"], lead["requested_demo"], lead["last_activity_days"]
    )
    score += urgency_component
    reasons.extend(urgency_reasons)

    if len(lead["pain_points"]) >= 2:
        score += 6
        reasons.append("Multiple operational pain points increase solution fit")

    score = min(score, 100)

    if score >= 80:
        tier = "hot"
        next_step = "Book discovery call and create CRM opportunity"
        recommended_channel = "email + call"
    elif score >= 65:
        tier = "qualified"
        next_step = "Send personalized email and route to sales owner"
        recommended_channel = "email"
    else:
        tier = "nurture"
        next_step = "Add to nurture sequence and collect more intent signals"
        recommended_channel = "email nurture"

    return {
        "score": score,
        "tier": tier,
        "next_step": next_step,
        "recommended_channel": recommended_channel,
        "reasons": reasons[:6],
    }


def hash_password(password: str, salt: str | None = None) -> str:
    salt_value = salt or secrets.token_hex(16)
    digest = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt_value.encode("utf-8"), 240000)
    return f"{salt_value}${digest.hex()}"


def verify_password(password: str, stored_hash: str) -> bool:
    salt, expected = stored_hash.split("$", 1)
    candidate = hash_password(password, salt)
    return hmac.compare_digest(candidate, f"{salt}${expected}")


def hash_token(token: str) -> str:
    return hashlib.sha256(f"{settings.auth_secret}:{token}".encode("utf-8")).hexdigest()


def fallback_outreach(lead: dict, qualification: dict, reason: str = "fallback activated") -> dict:
    focus = lead["pain_points"][0] if lead["pain_points"] else "manual pipeline work"
    subject = f"{lead['company']}: reducing {focus} with AI workflow automation"
    intro = (
        f"Hi {lead['name'].split()[0]}, I noticed {lead['company']} is evaluating ways to "
        f"improve {focus}."
    )
    value = (
        "We typically automate lead qualification, CRM updates, and follow-up routing so revenue teams "
        "move faster without increasing manual ops overhead."
    )
    hook = (
        f"Based on your current context, I would suggest a short session focused on "
        f"{qualification['next_step'].lower()}."
    )
    close = "If useful, I can also share a lightweight implementation plan and estimated rollout scope."
    return {
        "provider": "mock",
        "fallback_reason": reason,
        "subject": subject,
        "body": " ".join([intro, value, hook, close]),
        "cta": qualification["next_step"],
    }


def generate_outreach(lead: dict, qualification: dict) -> dict:
    provider_name = settings.llm_provider.lower()

    if provider_name == "mock":
        return fallback_outreach(lead, qualification, reason="LLM provider set to mock")

    if provider_name == "azure" and not settings.use_azure_openai:
        missing = []
        if not settings.azure_openai_api_key:
            missing.append("AZURE_OPENAI_API_KEY")
        if not settings.azure_openai_endpoint:
            missing.append("AZURE_OPENAI_ENDPOINT")
        if not settings.azure_openai_deployment:
            missing.append("AZURE_OPENAI_DEPLOYMENT")
        return fallback_outreach(
            lead,
            qualification,
            reason=f"Azure configuration incomplete: missing {', '.join(missing) or 'required settings'}",
        )

    if provider_name == "openai" and not settings.use_openai:
        missing = []
        if not settings.openai_api_key:
            missing.append("OPENAI_API_KEY")
        if not settings.openai_model:
            missing.append("OPENAI_MODEL")
        return fallback_outreach(
            lead,
            qualification,
            reason=f"OpenAI configuration incomplete: missing {', '.join(missing) or 'required settings'}",
        )

    if provider_name not in {"openai", "azure", "mock"}:
        return fallback_outreach(lead, qualification, reason=f"Unsupported LLM provider: {provider_name}")

    try:
        from openai import AzureOpenAI, OpenAI
    except Exception as exc:
        return fallback_outreach(lead, qualification, reason=f"OpenAI SDK import failed: {exc}")

    if settings.use_azure_openai:
        client = AzureOpenAI(
            api_key=settings.azure_openai_api_key,
            azure_endpoint=settings.azure_openai_endpoint,
            api_version=settings.azure_openai_api_version,
        )
        model_name = settings.azure_openai_deployment
        provider = "azure"
    else:
        client = OpenAI(api_key=settings.openai_api_key)
        model_name = settings.openai_model
        provider = "openai"

    prompt = f"""
You are generating a concise B2B outreach email for a sales automation consultancy.

Lead profile:
- Contact: {lead['name']} ({lead['role']})
- Company: {lead['company']}
- Industry: {lead['industry']}
- Need: {lead['need']}
- Pain points: {", ".join(lead['pain_points'])}
- Qualification tier: {qualification['tier']}
- Next step: {qualification['next_step']}

Return JSON with keys subject, body, and cta.
Keep the body under 120 words and make it practical, specific, and business-focused.
"""

    try:
        response = client.responses.create(
            model=model_name,
            input=prompt,
            text={"format": {"type": "json_object"}},
        )
        import json

        content = json.loads(response.output_text)
        return {
            "provider": provider,
            "fallback_reason": "",
            "subject": content.get("subject") or fallback_outreach(lead, qualification)["subject"],
            "body": content.get("body") or fallback_outreach(lead, qualification)["body"],
            "cta": content.get("cta") or qualification["next_step"],
        }
    except Exception as exc:
        return fallback_outreach(lead, qualification, reason=f"{provider} request failed: {exc}")


def build_crm_sync_payload(lead: dict, qualification: dict) -> dict:
    return {
        "synced_at": isoformat(utc_now()),
        "crm_status": "synced",
        "pipeline_stage": "SQL" if qualification["tier"] == "hot" else "MQL",
        "owner": "revops-team" if qualification["tier"] == "hot" else "growth-queue",
        "task_created": qualification["tier"] != "nurture",
    }


def create_tables() -> None:
    from database import engine

    Base.metadata.create_all(bind=engine)


def seed_initial_data() -> None:
    with session_scope() as session:
        has_leads = session.scalar(select(func.count()).select_from(Lead)) or 0
        if not has_leads:
            for item in get_seed_leads():
                session.add(Lead(**item))
            session.add(
                ActivityItem(
                    timestamp=utc_now(),
                    category="system",
                    message="Seeded lead inbox imported from demo channels.",
                )
            )

        existing_user = session.scalar(select(User).where(User.email == settings.demo_user_email))
        if not existing_user:
            session.add(
                User(
                    email=settings.demo_user_email,
                    full_name=settings.demo_user_name,
                    password_hash=hash_password(settings.demo_user_password),
                )
            )


def register_user(email: str, full_name: str, password: str) -> dict:
    with session_scope() as session:
        existing = session.scalar(select(User).where(User.email == email))
        if existing:
            raise AuthError("A user with this email already exists")
        user = User(email=email, full_name=full_name, password_hash=hash_password(password))
        session.add(user)
        session.flush()
        return serialize_user(user)


def create_auth_session(user: User, session: Session) -> tuple[str, dict]:
    token = secrets.token_urlsafe(32)
    expires_at = utc_now() + timedelta(hours=settings.auth_token_ttl_hours)
    session.execute(delete(UserSession).where(UserSession.user_id == user.id))
    session.add(
        UserSession(
            user_id=user.id,
            token_hash=hash_token(token),
            expires_at=expires_at,
        )
    )
    session.flush()
    return token, serialize_user(user)


def login_user(email: str, password: str) -> dict:
    with session_scope() as session:
        user = session.scalar(select(User).where(User.email == email))
        if not user or not verify_password(password, user.password_hash):
            raise AuthError("Invalid email or password")
        token, user_payload = create_auth_session(user, session)
        return {"access_token": token, "token_type": "bearer", "user": user_payload}


def get_current_user(token: str) -> User:
    if not token:
        raise HTTPException(status_code=401, detail="Missing bearer token")

    with session_scope() as session:
        record = session.scalar(
            select(UserSession).where(
                UserSession.token_hash == hash_token(token),
                UserSession.expires_at > utc_now(),
            )
        )
        if not record:
            raise HTTPException(status_code=401, detail="Invalid or expired token")

        user = session.get(User, record.user_id)
        if not user:
            raise HTTPException(status_code=401, detail="User session is no longer valid")
        session.expunge(user)
        return user


def get_me(user: User) -> dict:
    return serialize_user(user)


def list_leads(status: str | None = None) -> dict:
    with session_scope() as session:
        statement = select(Lead).order_by(Lead.updated_at.desc(), Lead.company.asc())
        if status:
            statement = statement.where(Lead.status == status)
        leads = session.scalars(statement).all()
        return {"items": [serialize_lead(lead) for lead in leads], "count": len(leads)}


def list_workflows() -> dict:
    with session_scope() as session:
        workflows = session.scalars(select(WorkflowRun).order_by(WorkflowRun.started_at.desc())).all()
        return {"items": [serialize_workflow(item) for item in workflows]}


def get_dashboard() -> dict:
    with session_scope() as session:
        leads = session.scalars(select(Lead)).all()
        activities = session.scalars(
            select(ActivityItem).order_by(ActivityItem.timestamp.desc()).limit(8)
        ).all()
        workflows = session.scalars(select(WorkflowRun).order_by(WorkflowRun.started_at.desc()).limit(5)).all()

        enriched = [lead for lead in leads if lead.qualification]
        hot = [lead for lead in leads if lead.status == "hot"]
        qualified = [lead for lead in leads if lead.status in {"hot", "qualified"}]
        forecast = sum(lead.annual_contract_value for lead in qualified)
        top_leads = sorted(leads, key=lambda item: (item.qualification or {}).get("score", 0), reverse=True)[:5]

        return {
            "metrics": [
                {"label": "Total leads", "value": len(leads), "hint": "Persisted in PostgreSQL via SQLAlchemy"},
                {"label": "Qualified pipeline", "value": len(qualified), "hint": "Leads ready for sales handling"},
                {"label": "Hot accounts", "value": len(hot), "hint": "High-intent leads with strong fit"},
                {"label": "Forecasted ACV", "value": f"${forecast:,}", "hint": "Potential revenue across qualified leads"},
            ],
            "recent_activity": [serialize_activity(item) for item in activities],
            "top_leads": [serialize_lead(item) for item in top_leads],
            "workflow_runs": [serialize_workflow(item) for item in workflows],
            "system_summary": {
                "qualified_count": len(qualified),
                "enriched_count": len(enriched),
                "average_score": round(
                    sum((lead.qualification or {}).get("score", 0) for lead in enriched) / max(1, len(enriched)),
                    1,
                ),
            },
        }


def get_lead_or_404(session: Session, lead_id: str) -> Lead:
    lead = session.get(Lead, lead_id)
    if not lead:
        raise LeadNotFoundError(f"Lead {lead_id} not found")
    return lead


def qualify_single_lead(lead_id: str) -> dict:
    with session_scope() as session:
        lead = get_lead_or_404(session, lead_id)
        lead.qualification = qualify_lead(serialize_lead(lead))
        session.flush()
        return {"lead": serialize_lead(lead)}


def draft_outreach(lead_id: str) -> dict:
    with session_scope() as session:
        lead = get_lead_or_404(session, lead_id)
        if not lead.qualification:
            lead.qualification = qualify_lead(serialize_lead(lead))
        lead.outreach = generate_outreach(serialize_lead(lead), lead.qualification)
        session.flush()
        return {"lead": serialize_lead(lead)}


def run_automation(user: User, lead_ids: list[str] | None = None, trigger: str = "manual") -> dict:
    with session_scope() as session:
        statement = select(Lead)
        if lead_ids:
            statement = statement.where(Lead.id.in_(lead_ids))
        selected = session.scalars(statement.order_by(Lead.company.asc())).all()

        qualified_count = 0
        nurtured_count = 0
        workflow = WorkflowRun(
            id=f"run-{uuid4().hex[:8]}",
            trigger=trigger,
            processed_count=len(selected),
            qualified_count=0,
            nurtured_count=0,
            synced_count=0,
            notes=[
                "Lead qualification completed",
                "Outreach drafts generated",
                "CRM sync simulated successfully",
            ],
            initiated_by_user_id=user.id,
        )
        session.add(workflow)
        session.flush()

        for lead in selected:
            lead_dict = serialize_lead(lead)
            qualification = qualify_lead(lead_dict)
            outreach = generate_outreach(lead_dict, qualification)
            crm_sync = build_crm_sync_payload(lead_dict, qualification)

            lead.qualification = qualification
            lead.outreach = outreach
            lead.crm_sync = crm_sync
            lead.owner = crm_sync["owner"]
            lead.status = qualification["tier"]

            if lead.status in {"hot", "qualified"}:
                qualified_count += 1
            else:
                nurtured_count += 1

            session.add_all(
                [
                    ActivityItem(
                        timestamp=utc_now(),
                        category="qualification",
                        lead_id=lead.id,
                        workflow_run_id=workflow.id,
                        message=f"{lead.company} scored {qualification['score']} and was marked as {qualification['tier']}.",
                    ),
                    ActivityItem(
                        timestamp=utc_now(),
                        category="outreach",
                        lead_id=lead.id,
                        workflow_run_id=workflow.id,
                        message=f"Generated outreach draft for {lead.company} using provider {outreach.get('provider', 'mock')}.",
                    ),
                    ActivityItem(
                        timestamp=utc_now(),
                        category="crm",
                        lead_id=lead.id,
                        workflow_run_id=workflow.id,
                        message=f"Synced {lead.company} to CRM and assigned owner {lead.owner}.",
                    ),
                ]
            )

        workflow.qualified_count = qualified_count
        workflow.nurtured_count = nurtured_count
        workflow.synced_count = len(selected)
        session.flush()
        return {
            "workflow": serialize_workflow(workflow),
            "processed_leads": [serialize_lead(lead) for lead in selected],
        }
