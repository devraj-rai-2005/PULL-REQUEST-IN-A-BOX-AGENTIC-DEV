import uuid
from typing import Optional
from arq import create_pool
from arq.connections import RedisSettings
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from backend.config.settings import get_settings
from backend.database.models import AgentEvent, FeatureRun, RunStatus
from backend.database.session import get_db_session

settings = get_settings()
router = APIRouter(prefix="/runs", tags=["Feature Runs"])


class CreateRunRequest(BaseModel):
    repo_url: str = Field(
        ..., json_schema_extra={"example": "https://github.com/octocat/Hello-World"}
    )
    repo_name: str = Field(
        ..., json_schema_extra={"example": "octocat/Hello-World"}
    )
    target_branch: str = Field(default="main")
    issue_title: str = Field(
        ..., json_schema_extra={"example": "Add rate-limited /api/v1/summarize endpoint"}
    )
    issue_spec: str = Field(
        ...,
        json_schema_extra={
            "example": "Create an authenticated endpoint with unit tests and token bucket rate limits."
        },
    )


class RunResponse(BaseModel):
    id: str
    repo_name: str
    target_branch: str
    feature_branch: str
    issue_title: str
    status: RunStatus
    pr_url: Optional[str] = None
    pr_number: Optional[int] = None
    error_summary: Optional[str] = None


@router.post("", response_model=RunResponse, status_code=202)
async def submit_feature_run(
    payload: CreateRunRequest,
    db: AsyncSession = Depends(get_db_session),
):
    """Submits a new feature task and enqueues it to the Arq background worker."""
    run_id = str(uuid.uuid4())
    clean_title = "".join(c for c in payload.issue_title.lower() if c.isalnum() or c in (" ", "-")).replace(" ", "-")[:20]
    feature_branch = f"agent/feat-{clean_title}-{run_id[:6]}"

    new_run = FeatureRun(
        id=run_id,
        repo_url=payload.repo_url,
        repo_name=payload.repo_name,
        target_branch=payload.target_branch,
        feature_branch=feature_branch,
        issue_title=payload.issue_title,
        issue_spec=payload.issue_spec,
        status=RunStatus.QUEUED,
    )
    db.add(new_run)
    await db.commit()
    await db.refresh(new_run)

    # Enqueue to Arq's default Redis queue
    arq_redis = await create_pool(RedisSettings.from_dsn(settings.REDIS_URL))
    job = await arq_redis.enqueue_job("execute_feature_run", run_id, _queue_name="arq:queue")
    print(f"--> ENQUEUED JOB TO ARQ: job_id={job.job_id if job else 'None'} for run_id={run_id}")
    await arq_redis.close()

    return new_run


@router.get("/{run_id}", response_model=RunResponse)
async def get_run_status(
    run_id: str,
    db: AsyncSession = Depends(get_db_session),
):
    result = await db.execute(select(FeatureRun).where(FeatureRun.id == run_id))
    run = result.scalar_one_or_none()
    if not run:
        raise HTTPException(status_code=404, detail="Run not found")
    return run


@router.get("/{run_id}/events")
async def get_run_events(
    run_id: str,
    db: AsyncSession = Depends(get_db_session),
):
    result = await db.execute(
        select(AgentEvent)
        .where(AgentEvent.run_id == run_id)
        .order_by(AgentEvent.timestamp.asc())
    )
    events = result.scalars().all()
    return [
        {
            "id": e.id,
            "agent_name": e.agent_name,
            "event_type": e.event_type,
            "payload": e.payload,
            "timestamp": e.timestamp.isoformat(),
        }
        for e in events
    ]