from pydantic import BaseModel, ConfigDict, EmailStr, Field


class HealthResponse(BaseModel):
    status: str


class MetricSchema(BaseModel):
    label: str
    value: str | int | float
    hint: str


class ActivitySchema(BaseModel):
    timestamp: str
    category: str
    message: str
    lead_id: str | None = None


class LeadSchema(BaseModel):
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
    qualification: dict = Field(default_factory=dict)
    outreach: dict = Field(default_factory=dict)
    crm_sync: dict = Field(default_factory=dict)


class WorkflowSchema(BaseModel):
    id: str
    started_at: str
    trigger: str
    processed_count: int
    qualified_count: int
    nurtured_count: int
    synced_count: int
    notes: list[str]


class DashboardSummarySchema(BaseModel):
    qualified_count: int
    enriched_count: int
    average_score: float


class DashboardResponse(BaseModel):
    metrics: list[MetricSchema]
    recent_activity: list[ActivitySchema]
    top_leads: list[LeadSchema]
    workflow_runs: list[WorkflowSchema]
    system_summary: DashboardSummarySchema


class LeadsResponse(BaseModel):
    items: list[LeadSchema]
    count: int


class LeadResponse(BaseModel):
    lead: LeadSchema


class WorkflowsResponse(BaseModel):
    items: list[WorkflowSchema]


class WorkflowRunRequest(BaseModel):
    lead_ids: list[str] | None = Field(default=None)


class WorkflowRunResponse(BaseModel):
    workflow: WorkflowSchema
    processed_leads: list[LeadSchema]


class UserSchema(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    email: EmailStr
    full_name: str
    created_at: str


class AuthRegisterRequest(BaseModel):
    email: EmailStr
    full_name: str = Field(min_length=2, max_length=255)
    password: str = Field(min_length=8, max_length=128)


class AuthLoginRequest(BaseModel):
    email: EmailStr
    password: str = Field(min_length=8, max_length=128)


class AuthResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserSchema
