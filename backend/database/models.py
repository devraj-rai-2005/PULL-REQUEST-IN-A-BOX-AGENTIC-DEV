import enum
import uuid
from datetime import datetime
from typing import Any, Dict, List, Optional

from sqlalchemy import DateTime, Enum, ForeignKey, Integer, String, Text
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column, relationship

from backend.database.session import Base


class RunStatus(str, enum.Enum):
    QUEUED = "QUEUED"
    CLONING = "CLONING"
    INDEXING = "INDEXING"
    PLANNING = "PLANNING"
    DEVELOPING = "DEVELOPING"
    TESTING = "TESTING"
    REVIEWING = "REVIEWING"
    SELF_HEALING = "SELF_HEALING"
    COMPLETED = "COMPLETED"
    FAILED = "FAILED"


class FeatureRun(Base):
    __tablename__ = "feature_runs"

    id: Mapped[str] = mapped_column(
        String(36), primary_key=True, default=lambda: str(uuid.uuid4())
    )
    repo_url: Mapped[str] = mapped_column(String(255), nullable=False)
    repo_name: Mapped[str] = mapped_column(String(128), nullable=False)
    target_branch: Mapped[str] = mapped_column(String(128), default="main")
    feature_branch: Mapped[str] = mapped_column(String(128), nullable=False)
    issue_title: Mapped[str] = mapped_column(String(255), nullable=False)
    issue_spec: Mapped[str] = mapped_column(Text, nullable=False)

    status: Mapped[RunStatus] = mapped_column(
        Enum(RunStatus), default=RunStatus.QUEUED, nullable=False
    )
    healing_iterations: Mapped[int] = mapped_column(Integer, default=0)

    pr_url: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    pr_number: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    error_summary: Mapped[Optional[str]] = mapped_column(Text, nullable=True)

    created_at: Mapped[datetime] = mapped_column(
        DateTime, default=datetime.utcnow, nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False
    )

    events: Mapped[List["AgentEvent"]] = relationship(
        "AgentEvent", back_populates="run", cascade="all, delete-orphan"
    )


class AgentEvent(Base):
    __tablename__ = "agent_events"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    run_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("feature_runs.id"), nullable=False, index=True
    )
    agent_name: Mapped[str] = mapped_column(String(64), nullable=False)
    event_type: Mapped[str] = mapped_column(
        String(64), nullable=False
    )  # e.g., 'message', 'tool_call', 'sandbox_exec'
    payload: Mapped[Dict[str, Any]] = mapped_column(JSONB, nullable=False)
    timestamp: Mapped[datetime] = mapped_column(
        DateTime, default=datetime.utcnow, nullable=False
    )

    run: Mapped["FeatureRun"] = relationship("FeatureRun", back_populates="events")