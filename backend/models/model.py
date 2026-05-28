from datetime import datetime, timezone

from sqlalchemy import JSON, Boolean, DateTime, ForeignKey, Integer, String, Text
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship


def utc_now() -> datetime:
    return datetime.now(timezone.utc)


class Base(DeclarativeBase):
    pass


class User(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    email: Mapped[str] = mapped_column(String(255), unique=True, index=True)
    full_name: Mapped[str] = mapped_column(String(255))
    password_hash: Mapped[str] = mapped_column(String(255))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now)

    sessions: Mapped[list["UserSession"]] = relationship(back_populates="user", cascade="all, delete-orphan")


class UserSession(Base):
    __tablename__ = "user_sessions"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), index=True)
    token_hash: Mapped[str] = mapped_column(String(128), unique=True, index=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now)
    expires_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))

    user: Mapped["User"] = relationship(back_populates="sessions")


class Lead(Base):
    __tablename__ = "leads"

    id: Mapped[str] = mapped_column(String(64), primary_key=True)
    name: Mapped[str] = mapped_column(String(255))
    role: Mapped[str] = mapped_column(String(255))
    company: Mapped[str] = mapped_column(String(255), index=True)
    industry: Mapped[str] = mapped_column(String(120))
    team_size: Mapped[int] = mapped_column(Integer)
    region: Mapped[str] = mapped_column(String(120))
    email: Mapped[str] = mapped_column(String(255), unique=True)
    source: Mapped[str] = mapped_column(String(120))
    need: Mapped[str] = mapped_column(Text)
    pain_points: Mapped[list[str]] = mapped_column(JSON, default=list)
    budget_band: Mapped[str] = mapped_column(String(50))
    engagement_score: Mapped[int] = mapped_column(Integer)
    last_activity_days: Mapped[int] = mapped_column(Integer)
    requested_demo: Mapped[bool] = mapped_column(Boolean, default=False)
    data_readiness: Mapped[str] = mapped_column(String(50))
    annual_contract_value: Mapped[int] = mapped_column(Integer)
    status: Mapped[str] = mapped_column(String(50), default="new", index=True)
    owner: Mapped[str] = mapped_column(String(120), default="unassigned")
    created_at: Mapped[str] = mapped_column(String(40))
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now, onupdate=utc_now)
    qualification: Mapped[dict] = mapped_column(JSON, default=dict)
    outreach: Mapped[dict] = mapped_column(JSON, default=dict)
    crm_sync: Mapped[dict] = mapped_column(JSON, default=dict)

    activities: Mapped[list["ActivityItem"]] = relationship(back_populates="lead")


class WorkflowRun(Base):
    __tablename__ = "workflow_runs"

    id: Mapped[str] = mapped_column(String(64), primary_key=True)
    started_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now, index=True)
    trigger: Mapped[str] = mapped_column(String(60))
    processed_count: Mapped[int] = mapped_column(Integer)
    qualified_count: Mapped[int] = mapped_column(Integer)
    nurtured_count: Mapped[int] = mapped_column(Integer)
    synced_count: Mapped[int] = mapped_column(Integer)
    notes: Mapped[list[str]] = mapped_column(JSON, default=list)
    initiated_by_user_id: Mapped[int | None] = mapped_column(ForeignKey("users.id"), nullable=True)

    activities: Mapped[list["ActivityItem"]] = relationship(back_populates="workflow_run")


class ActivityItem(Base):
    __tablename__ = "activity_items"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    timestamp: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now, index=True)
    category: Mapped[str] = mapped_column(String(60))
    message: Mapped[str] = mapped_column(Text)
    lead_id: Mapped[str | None] = mapped_column(ForeignKey("leads.id"), nullable=True)
    workflow_run_id: Mapped[str | None] = mapped_column(ForeignKey("workflow_runs.id"), nullable=True)

    lead: Mapped["Lead | None"] = relationship(back_populates="activities")
    workflow_run: Mapped["WorkflowRun | None"] = relationship(back_populates="activities")
