import asyncio
import time
from pathlib import Path
from typing import Dict, Optional

import docker
from docker.errors import APIError, DockerException, NotFound
from docker.models.containers import Container

from backend.config.settings import get_settings
from backend.core.logging import logger
from backend.observability.guardrails import CommandGuardrail
from backend.sandbox.executor import ExecutionResult, SandboxExecutionError

settings = get_settings()


class DockerSandboxManager:
    """
    Manages isolated, ephemeral Docker containers for executing untrusted
    code, test runners, and static linters safely with pre-execution guardrails.
    """

    def __init__(self, workspace_path: Path):
        self.workspace_path = workspace_path.resolve()
        try:
            self.client = docker.from_env()
            self.client.ping()
        except DockerException as e:
            logger.error("Failed to connect to Docker daemon", error=str(e))
            raise SandboxExecutionError(f"Docker daemon unreachable: {e}") from e

        self.container: Optional[Container] = None

    def start_sandbox(self) -> str:
        """Spawns an isolated container with mounted workspace and strict cgroups."""
        if self.container:
            return self.container.id

        try:
            mem_limit = settings.SANDBOX_CONTAINER_MEMORY_LIMIT
            cpu_quota = int(settings.SANDBOX_CONTAINER_CPU_LIMIT * 100000)

            logger.info(
                "Spinning up ephemeral sandbox",
                image=settings.DOCKER_SANDBOX_IMAGE,
                workspace=str(self.workspace_path),
            )

            self.container = self.client.containers.run(
                image=settings.DOCKER_SANDBOX_IMAGE,
                command="sleep infinity",
                detach=True,
                network_mode="none",
                mem_limit=mem_limit,
                cpu_quota=cpu_quota,
                cpu_period=100000,
                pids_limit=100,
                cap_drop=["ALL"],
                security_opt=["no-new-privileges:true"],
                volumes={
                    str(self.workspace_path): {
                        "bind": "/workspace",
                        "mode": "rw",
                    }
                },
                working_dir="/workspace",
                remove=False,
            )
            
            return self.container.id
        except APIError as e:
            logger.error("Docker API error during sandbox spin-up", error=str(e))
            raise SandboxExecutionError(f"Could not initialize container: {e}") from e

    async def execute_command(
        self,
        command: str,
        timeout: Optional[int] = None,
        env: Optional[Dict[str, str]] = None,
    ) -> ExecutionResult:
        """
        Validates command safety against CommandGuardrail, then executes
        inside the active container with non-blocking timeout handling.
        """
        # 1. Pre-execution Safety Guardrail Check
        is_safe, reason = CommandGuardrail.validate_command(command)
        if not is_safe:
            logger.warn("Blocked dangerous sandbox command", command=command, reason=reason)
            return ExecutionResult(
                exit_code=126,  # Standard shell exit code for command invoked cannot execute
                stdout="",
                stderr=f"SECURITY_GUARDRAIL_BLOCKED: {reason}",
                duration_seconds=0.001,
                timed_out=False,
            )

        if not self.container:
            self.start_sandbox()

        timeout_sec = timeout or settings.SANDBOX_TIMEOUT_SECONDS
        start_time = time.time()

        exec_env = env or {}
        exec_env.update({"PYTHONPATH": "/workspace"})

        logger.debug("Running sandbox command", command=command, timeout=timeout_sec)

        loop = asyncio.get_running_loop()

        def _run_exec():
            exec_instance = self.client.api.exec_create(
                container=self.container.id,
                cmd=["bash", "-c", command],
                environment=exec_env,
                workdir="/workspace",
                user="sandboxuser",
            )
            output = self.client.api.exec_start(exec_instance["Id"], demux=True)
            inspect_data = self.client.api.exec_inspect(exec_instance["Id"])
            exit_code = inspect_data.get("ExitCode", -1)
            return exit_code, output

        try:
            exit_code, output = await asyncio.wait_for(
                loop.run_in_executor(None, _run_exec),
                timeout=float(timeout_sec),
            )
            duration = time.time() - start_time
            stdout_raw, stderr_raw = output or (b"", b"")
            stdout = (stdout_raw or b"").decode("utf-8", errors="replace")
            stderr = (stderr_raw or b"").decode("utf-8", errors="replace")

            return ExecutionResult(
                exit_code=exit_code,
                stdout=stdout,
                stderr=stderr,
                duration_seconds=duration,
                timed_out=False,
            )

        except asyncio.TimeoutError:
            duration = time.time() - start_time
            logger.warn("Sandbox command timed out", command=command, duration=duration)
            return ExecutionResult(
                exit_code=-1,
                stdout="",
                stderr=f"Command execution timed out after {timeout_sec} seconds.",
                duration_seconds=duration,
                timed_out=True,
            )
        except Exception as e:
            logger.error("Failed executing command in container", error=str(e))
            raise SandboxExecutionError(f"Command execution failed: {e}") from e

    def stop_and_cleanup(self) -> None:
        """Destroys and removes the container."""
        if not self.container:
            return

        try:
            logger.info("Tearing down sandbox container", container_id=self.container.id[:12])
            self.container.stop(timeout=2)
            self.container.remove(v=True, force=True)
        except NotFound:
            pass
        except Exception as e:
            logger.warning("Error during sandbox cleanup", error=str(e))
        finally:
            self.container = None

    def __enter__(self):
        self.start_sandbox()
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        self.stop_and_cleanup()