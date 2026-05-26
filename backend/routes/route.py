from fastapi import APIRouter, HTTPException

from schemas.schema import (
    DashboardResponse,
    HealthResponse,
    LeadResponse,
    LeadsResponse,
    WorkflowRunRequest,
    WorkflowRunResponse,
    WorkflowsResponse,
)
from services.service import LeadNotFoundError, leadops_service


router = APIRouter(prefix="/api", tags=["leadops"])


@router.get("/health", response_model=HealthResponse)
def health() -> dict:
    return {"status": "ok"}


@router.get("/dashboard", response_model=DashboardResponse)
def dashboard() -> dict:
    return leadops_service.get_dashboard()


@router.get("/leads", response_model=LeadsResponse)
def list_leads(status: str | None = None) -> dict:
    return leadops_service.list_leads(status=status)


@router.get("/workflows", response_model=WorkflowsResponse)
def list_workflows() -> dict:
    return leadops_service.list_workflows()


@router.post("/workflows/run", response_model=WorkflowRunResponse)
def run_automation(payload: WorkflowRunRequest) -> dict:
    return leadops_service.run_automation(lead_ids=payload.lead_ids, trigger="manual")


@router.post("/leads/{lead_id}/qualify", response_model=LeadResponse)
def qualify_single_lead(lead_id: str) -> dict:
    try:
        return leadops_service.qualify_single_lead(lead_id)
    except LeadNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


@router.post("/leads/{lead_id}/outreach", response_model=LeadResponse)
def draft_outreach(lead_id: str) -> dict:
    try:
        return leadops_service.draft_outreach(lead_id)
    except LeadNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
