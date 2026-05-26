from uuid import uuid4

from data.seed import get_seed_leads
from models.model import ActivityItem, Lead, WorkflowRun, utc_now


ICP_INDUSTRIES = {"saas", "ecommerce", "logistics", "manufacturing", "healthtech"}
TARGET_REGIONS = {"Germany", "Netherlands", "United Kingdom", "United States"}


class LeadNotFoundError(Exception):
    pass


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


def generate_outreach(lead: dict, qualification: dict) -> dict:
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
        f"Based on your current context, I would suggest a short session focused on {qualification['next_step'].lower()}."
    )
    close = "If useful, I can also share a lightweight implementation plan and estimated rollout scope."

    return {
        "subject": subject,
        "body": " ".join([intro, value, hook, close]),
        "cta": qualification["next_step"],
    }


def build_crm_sync_payload(lead: dict, qualification: dict) -> dict:
    return {
        "synced_at": utc_now(),
        "crm_status": "synced",
        "pipeline_stage": "SQL" if qualification["tier"] == "hot" else "MQL",
        "owner": "revops-team" if qualification["tier"] == "hot" else "growth-queue",
        "task_created": qualification["tier"] != "nurture",
    }


class LeadOpsService:
    def __init__(self) -> None:
        self.leads = [Lead(**item) for item in get_seed_leads()]
        self.workflow_runs: list[WorkflowRun] = []
        self.activity = [
            ActivityItem(
                timestamp="2026-05-15T08:45:00Z",
                category="system",
                message="Seeded lead inbox imported from demo channels.",
            )
        ]

    def get_dashboard(self) -> dict:
        enriched = [lead for lead in self.leads if lead.qualification]
        hot = [lead for lead in self.leads if lead.status == "hot"]
        qualified = [lead for lead in self.leads if lead.status in {"hot", "qualified"}]
        forecast = sum(lead.annual_contract_value for lead in qualified)
        return {
            "metrics": [
                {"label": "Total leads", "value": len(self.leads), "hint": "Seeded from inbound and outbound channels"},
                {"label": "Qualified pipeline", "value": len(qualified), "hint": "Leads ready for sales handling"},
                {"label": "Hot accounts", "value": len(hot), "hint": "High-intent leads with strong fit"},
                {"label": "Forecasted ACV", "value": f"${forecast:,}", "hint": "Potential revenue across qualified leads"},
            ],
            "recent_activity": [item.to_dict() for item in self.activity[-8:]][::-1],
            "top_leads": sorted(
                [lead.to_dict() for lead in self.leads],
                key=lambda item: item.get("qualification", {}).get("score", 0),
                reverse=True,
            )[:5],
            "workflow_runs": [run.to_dict() for run in self.workflow_runs[-5:]][::-1],
            "system_summary": {
                "qualified_count": len(qualified),
                "enriched_count": len(enriched),
                "average_score": round(
                    sum(lead.qualification.get("score", 0) for lead in self.leads if lead.qualification)
                    / max(1, len(enriched)),
                    1,
                ),
            },
        }

    def list_leads(self, status: str | None = None) -> dict:
        leads = [lead.to_dict() for lead in self.leads]
        if status:
            leads = [lead for lead in leads if lead["status"] == status]
        return {"items": leads, "count": len(leads)}

    def list_workflows(self) -> dict:
        return {"items": [run.to_dict() for run in self.workflow_runs][::-1]}

    def get_lead(self, lead_id: str) -> Lead:
        for lead in self.leads:
            if lead.id == lead_id:
                return lead
        raise LeadNotFoundError(f"Lead {lead_id} not found")

    def qualify_single_lead(self, lead_id: str) -> dict:
        lead = self.get_lead(lead_id)
        lead.qualification = qualify_lead(lead.to_dict())
        return {"lead": lead.to_dict()}

    def draft_outreach(self, lead_id: str) -> dict:
        lead = self.get_lead(lead_id)
        if not lead.qualification:
            lead.qualification = qualify_lead(lead.to_dict())
        lead.outreach = generate_outreach(lead.to_dict(), lead.qualification)
        return {"lead": lead.to_dict()}

    def _process_lead(self, lead: Lead) -> list[ActivityItem]:
        qualification = qualify_lead(lead.to_dict())
        lead.qualification = qualification
        lead.outreach = generate_outreach(lead.to_dict(), qualification)
        lead.crm_sync = build_crm_sync_payload(lead.to_dict(), qualification)
        lead.owner = lead.crm_sync["owner"]
        lead.status = qualification["tier"]

        return [
            ActivityItem(
                timestamp=utc_now(),
                category="qualification",
                lead_id=lead.id,
                message=f"{lead.company} scored {qualification['score']} and was marked as {qualification['tier']}.",
            ),
            ActivityItem(
                timestamp=utc_now(),
                category="outreach",
                lead_id=lead.id,
                message=f"Generated outreach draft for {lead.company} using {qualification['recommended_channel']}.",
            ),
            ActivityItem(
                timestamp=utc_now(),
                category="crm",
                lead_id=lead.id,
                message=f"Synced {lead.company} to CRM and assigned owner {lead.owner}.",
            ),
        ]

    def run_automation(self, lead_ids: list[str] | None = None, trigger: str = "manual") -> dict:
        selected = [lead for lead in self.leads if not lead_ids or lead.id in lead_ids]
        activity: list[ActivityItem] = []
        qualified = 0
        nurtured = 0
        synced = 0

        for lead in selected:
            activity.extend(self._process_lead(lead))
            synced += 1
            if lead.status in {"hot", "qualified"}:
                qualified += 1
            else:
                nurtured += 1

        workflow = WorkflowRun(
            id=f"run-{uuid4().hex[:8]}",
            started_at=utc_now(),
            trigger=trigger,
            processed_count=len(selected),
            qualified_count=qualified,
            nurtured_count=nurtured,
            synced_count=synced,
            notes=[
                "Lead qualification completed",
                "Outreach drafts generated",
                "CRM sync simulated successfully",
            ],
        )
        self.workflow_runs.append(workflow)
        self.activity.extend(activity)

        return {
            "workflow": workflow.to_dict(),
            "processed_leads": [lead.to_dict() for lead in self.leads if not lead_ids or lead.id in lead_ids],
        }


leadops_service = LeadOpsService()
