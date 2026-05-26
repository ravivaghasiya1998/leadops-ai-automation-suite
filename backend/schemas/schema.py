from pydantic import BaseModel, Field


class WorkflowRunRequest(BaseModel):
    lead_ids: list[str] | None = Field(default=None)


class HealthResponse(BaseModel):
    status: str


class DashboardResponse(BaseModel):
    metrics: list[dict]
    recent_activity: list[dict]
    top_leads: list[dict]
    workflow_runs: list[dict]
    system_summary: dict


class LeadsResponse(BaseModel):
    items: list[dict]
    count: int


class LeadResponse(BaseModel):
    lead: dict


class WorkflowsResponse(BaseModel):
    items: list[dict]


class WorkflowRunResponse(BaseModel):
    workflow: dict
    processed_leads: list[dict]

