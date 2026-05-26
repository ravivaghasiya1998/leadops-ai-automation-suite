from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Any


def utc_now() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")


@dataclass
class Lead:
    id: str
    name: str
    role: str
    company: str
    industry: str
    team_size: int
    region: str
    email: str
    source: str
    need: str
    pain_points: list[str]
    budget_band: str
    engagement_score: int
    last_activity_days: int
    requested_demo: bool
    data_readiness: str
    annual_contract_value: int
    status: str
    owner: str
    created_at: str
    qualification: dict[str, Any] = field(default_factory=dict)
    outreach: dict[str, Any] = field(default_factory=dict)
    crm_sync: dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        return {
            "id": self.id,
            "name": self.name,
            "role": self.role,
            "company": self.company,
            "industry": self.industry,
            "team_size": self.team_size,
            "region": self.region,
            "email": self.email,
            "source": self.source,
            "need": self.need,
            "pain_points": self.pain_points,
            "budget_band": self.budget_band,
            "engagement_score": self.engagement_score,
            "last_activity_days": self.last_activity_days,
            "requested_demo": self.requested_demo,
            "data_readiness": self.data_readiness,
            "annual_contract_value": self.annual_contract_value,
            "status": self.status,
            "owner": self.owner,
            "created_at": self.created_at,
            "qualification": self.qualification,
            "outreach": self.outreach,
            "crm_sync": self.crm_sync,
        }


@dataclass
class WorkflowRun:
    id: str
    started_at: str
    trigger: str
    processed_count: int
    qualified_count: int
    nurtured_count: int
    synced_count: int
    notes: list[str]

    def to_dict(self) -> dict[str, Any]:
        return {
            "id": self.id,
            "started_at": self.started_at,
            "trigger": self.trigger,
            "processed_count": self.processed_count,
            "qualified_count": self.qualified_count,
            "nurtured_count": self.nurtured_count,
            "synced_count": self.synced_count,
            "notes": self.notes,
        }


@dataclass
class ActivityItem:
    timestamp: str
    category: str
    message: str
    lead_id: str | None = None

    def to_dict(self) -> dict[str, Any]:
        return {
            "timestamp": self.timestamp,
            "category": self.category,
            "message": self.message,
            "lead_id": self.lead_id,
        }

