from fastapi import APIRouter, Depends, HTTPException
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from schemas.schema import (
    AuthLoginRequest,
    AuthRegisterRequest,
    AuthResponse,
    DashboardResponse,
    HealthResponse,
    LeadResponse,
    LeadsResponse,
    UserSchema,
    WorkflowRunRequest,
    WorkflowRunResponse,
    WorkflowsResponse,
)
from services.service import (
    AuthError,
    LeadNotFoundError,
    draft_outreach,
    get_current_user,
    get_dashboard,
    get_me,
    list_leads,
    list_workflows,
    login_user,
    qualify_single_lead,
    register_user,
    run_automation,
)


router = APIRouter(prefix="/api", tags=["leadops"])
bearer_scheme = HTTPBearer(auto_error=False)


def require_current_user(credentials: HTTPAuthorizationCredentials | None = Depends(bearer_scheme)):
    if credentials is None:
        raise HTTPException(status_code=401, detail="Missing bearer token")
    return get_current_user(credentials.credentials)


@router.get("/health", response_model=HealthResponse)
def health() -> dict:
    return {"status": "ok"}


@router.post("/auth/register", response_model=UserSchema)
def register(payload: AuthRegisterRequest) -> dict:
    try:
        return register_user(payload.email, payload.full_name, payload.password)
    except AuthError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@router.post("/auth/login", response_model=AuthResponse)
def login(payload: AuthLoginRequest) -> dict:
    try:
        return login_user(payload.email, payload.password)
    except AuthError as exc:
        raise HTTPException(status_code=401, detail=str(exc)) from exc


@router.get("/auth/me", response_model=UserSchema)
def me(user=Depends(require_current_user)) -> dict:
    return get_me(user)


@router.get("/dashboard", response_model=DashboardResponse)
def dashboard(_: dict = Depends(require_current_user)) -> dict:
    return get_dashboard()


@router.get("/leads", response_model=LeadsResponse)
def leads(status: str | None = None, _: dict = Depends(require_current_user)) -> dict:
    return list_leads(status=status)


@router.get("/workflows", response_model=WorkflowsResponse)
def workflows(_: dict = Depends(require_current_user)) -> dict:
    return list_workflows()


@router.post("/workflows/run", response_model=WorkflowRunResponse)
def run_workflow(payload: WorkflowRunRequest, user=Depends(require_current_user)) -> dict:
    return run_automation(user=user, lead_ids=payload.lead_ids, trigger="manual")


@router.post("/leads/{lead_id}/qualify", response_model=LeadResponse)
def qualify_lead_route(lead_id: str, _: dict = Depends(require_current_user)) -> dict:
    try:
        return qualify_single_lead(lead_id)
    except LeadNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


@router.post("/leads/{lead_id}/outreach", response_model=LeadResponse)
def draft_outreach_route(lead_id: str, _: dict = Depends(require_current_user)) -> dict:
    try:
        return draft_outreach(lead_id)
    except LeadNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
