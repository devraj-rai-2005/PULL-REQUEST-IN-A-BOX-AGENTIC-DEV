import os
os.environ["AUTOGEN_DISABLE_TELEMETRY"] = "true"
os.environ["OTEL_PYTHON_DISABLED"] = "true"




import asyncio
from pathlib import Path
import subprocess
from typing import Any
from arq.connections import RedisSettings
from sqlalchemy import select

from backend.agents.team import build_dev_team
from backend.config.settings import get_settings
from backend.core.events import broadcaster
from backend.core.logging import logger
from backend.database.models import AgentEvent, FeatureRun, RunStatus
from backend.database.session import AsyncSessionLocal
from backend.rag.retriever import HybridCodeRetriever
from backend.sandbox.manager import DockerSandboxManager
from backend.tools.github_client import GitHubOps

settings = get_settings()


def serialize_content(content: Any) -> str:
    """Safely converts AutoGen message content, tool calls, and lists to plain text."""
    if content is None:
        return ""
    if isinstance(content, str):
        return content
    if isinstance(content, list):
        parts = []
        for item in content:
            if hasattr(item, "name") and hasattr(item, "arguments"):
                parts.append(f"[Tool Call: {item.name}({item.arguments})]")
            elif hasattr(item, "content"):
                parts.append(str(item.content))
            else:
                parts.append(str(item))
        return "\n".join(parts)
    return str(content)


async def execute_feature_run(ctx: dict[str, Any], run_id: str) -> None:
    """Executes the autonomous multi-agent feature engineering lifecycle."""
    logger.info("Worker picked up feature run", run_id=run_id)

    async with AsyncSessionLocal() as session:
        result = await session.execute(select(FeatureRun).where(FeatureRun.id == run_id))
        run = result.scalar_one_or_none()
        if not run:
            logger.error("FeatureRun not found", run_id=run_id)
            return

        workspace_dir = settings.SANDBOX_WORKSPACE_ROOT / run.id
        git_ops = GitHubOps(workspace_dir, run.repo_name)
        sandbox = DockerSandboxManager(workspace_dir)

        async def set_status(new_status: RunStatus, extra_data: dict[str, Any] | None = None) -> None:
            run.status = new_status
            await session.commit()
            payload: dict[str, Any] = {
                "status": new_status.value if hasattr(new_status, "value") else str(new_status)
            }
            if extra_data:
                payload.update(extra_data)
            await broadcaster.publish_event(run.id, "status_change", payload)

        try:
            # 1. Clone & Branch Setup
            await set_status(RunStatus.CLONING)
            git_ops.clone_repository(run.repo_url)
            git_ops.create_and_checkout_branch(run.feature_branch)

            # 2. Index Codebase for Hybrid Retrieval
            await set_status(RunStatus.INDEXING)
            search_engine = HybridCodeRetriever(workspace_path=workspace_dir)
            search_engine.index_workspace()

            # 3. Assemble Dev Team
            await set_status(RunStatus.PLANNING)
            team = build_dev_team(
                workspace_path=workspace_dir,
                repo_full_name=run.repo_name,
                sandbox_manager=sandbox,
            )

            initial_prompt = (
                f"Feature Ticket Title: {run.issue_title}\n\n"
                f"Requirements:\n{run.issue_spec}\n\n"
                f"Implement the requested feature cleanly with unit tests, execute them in the sandbox, and iterate until green."
            )

            await set_status(RunStatus.DEVELOPING)

            # Stream turns live to DB and connected WebSockets
            async for event in team.run_stream(task=initial_prompt):
                source = getattr(event, "source", None)
                content = getattr(event, "content", None)

                messages_to_process: list[tuple[str, str]] = []
                if hasattr(event, "messages") and event.messages:
                    for msg in event.messages:
                        messages_to_process.append((
                            getattr(msg, "source", "agent"),
                            serialize_content(getattr(msg, "content", ""))
                        ))
                elif source and content is not None:
                    messages_to_process.append((source, serialize_content(content)))

                for m_source, m_content in messages_to_process:
                    if not m_content.strip():
                        continue

                    # Persist event to PostgreSQL
                    agent_ev = AgentEvent(
                        run_id=run.id,
                        agent_name=m_source,
                        event_type="agent_message",
                        payload={"content": m_content},
                    )
                    session.add(agent_ev)
                    await session.commit()

                    # Stream packet to WebSocket clients
                    await broadcaster.publish_event(
                        run.id,
                        "agent_message",
                        {
                            "agent": m_source,
                            "content": m_content,
                        }
                    )

                # Brief pause between processed iterations
                await asyncio.sleep(1)

            # 4. Verify Code Was Written Before Opening PR
            status_check = subprocess.run(
                ["git", "status", "--porcelain"],
                cwd=str(workspace_dir),
                capture_output=True,
                text=True,
            )

            if not status_check.stdout.strip():
                raise RuntimeError(
                    "Agents completed without writing any files to disk. "
                    "Aborting PR creation to prevent empty commits."
                )

            # 5. Commit, Push, and Open PR
            git_ops.commit_all_changes(f"feat: {run.issue_title}")
            git_ops.push_branch(run.feature_branch)
            pr_data = await git_ops.create_pull_request(
                title=f"feat: {run.issue_title}",
                body=f"Autonomous PR created by PR-in-a-Box.\n\n### Issue:\n{run.issue_spec}",
                head_branch=run.feature_branch,
                base_branch=run.target_branch,
            )

            run.pr_url = pr_data.get("pr_url")
            run.pr_number = pr_data.get("pr_number")

            await set_status(RunStatus.COMPLETED, {
                "pr_url": run.pr_url,
                "pr_number": run.pr_number,
            })
            logger.info("Run finished successfully", pr_url=run.pr_url)

        except Exception as e:
            logger.error("Run pipeline failed", error=str(e), run_id=run.id, exc_info=True)
            await session.rollback()
            run.status = RunStatus.FAILED
            run.error_summary = str(e)
            await session.commit()
            await broadcaster.publish_event(run.id, "status_change", {
                "status": "FAILED",
                "error": str(e),
            })
        finally:
            sandbox.stop_and_cleanup()


class WorkerSettings:
    functions = [execute_feature_run]
    redis_settings = RedisSettings.from_dsn(settings.REDIS_URL)
    queue_name = "arq:queue"
    max_jobs = 5
    job_timeout = 900