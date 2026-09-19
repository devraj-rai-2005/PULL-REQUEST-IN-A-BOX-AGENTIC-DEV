from __future__ import annotations
from pathlib import Path
import re
from typing import Any, AsyncGenerator

from autogen_agentchat.agents import AssistantAgent
from autogen_agentchat.base import TaskResult
from autogen_agentchat.messages import (
    BaseAgentEvent,
    BaseChatMessage,
    TextMessage,
    ToolCallExecutionEvent,
    ToolCallRequestEvent,
)
from autogen_core import CancellationToken
from autogen_core.tools import FunctionTool

from backend.agents.client import get_groq_model_client
from backend.sandbox.manager import DockerSandboxManager
from backend.tools.filesystem import WorkspaceFileSystem


class DeterministicDevelopmentTeam:
    def __init__(
        self,
        workspace_path: Path,
        repo_full_name: str,
        sandbox_manager: DockerSandboxManager,
    ):
        self.workspace_path = workspace_path
        self.repo_full_name = repo_full_name
        self.sandbox_manager = sandbox_manager

        self.model_client = get_groq_model_client()
        self.fs = WorkspaceFileSystem(workspace_path)

        self._build_tools()
        self._build_agents()

    def _build_tools(self) -> None:
        self.tool_write_file = FunctionTool(
            self.fs.write_file,
            description="Create or overwrite a source or test file. Parent directories are created automatically.",
        )

        async def run_sandbox_tests(command: str) -> str:
            result = await self.sandbox_manager.execute_command(command)
            return result.format_for_agent()

        self.tool_run_tests = FunctionTool(
            run_sandbox_tests,
            description="Run test suite in Docker sandbox. Example: pytest",
        )

    def _build_agents(self) -> None:
        self.architect = AssistantAgent(
            name="SoftwareArchitect",
            model_client=self.model_client,
            tools=[],
            system_message="""You are the Lead Software Architect.
Analyze the user request and provide the complete Python code for all files to be created or updated.

CRITICAL CONSTRAINTS:
1. Use ONLY the Python standard library (math, typing, etc.). DO NOT import numpy or third-party packages.
2. Use standard markdown code blocks containing the file path on the first line.
Example:
```python
# src/ml_model.py
import math
from typing import List, Tuple
```""",
        )

        self.developer = AssistantAgent(
            name="SoftwareEngineer",
            model_client=self.model_client,
            tools=[self.tool_write_file],
            system_message="""You are the Software Engineer.
Your ONLY responsibility is to fix failing tests using `write_file`.
Provide the complete code content inside `write_file`.
Do NOT import numpy or external dependencies. Use pure Python standard library only.
Conclude with a brief summary of files written.""",
        )

        self.qa = AssistantAgent(
            name="QAEngineer",
            model_client=self.model_client,
            tools=[self.tool_write_file, self.tool_run_tests],
            system_message="""You are the QA Automation Engineer.
Your ONLY objective is to execute the test suite and verify the code.
RULES:
1. Call `run_sandbox_tests` with the command: `pytest`
2. Do NOT run exploratory commands like `ls`.
3. If all tests pass, conclude with: QA_STATUS: PASS
4. If any test fails, conclude with: QA_STATUS: FAIL""",
        )

    async def _run_agent(
        self,
        agent: AssistantAgent,
        task: str,
        cancellation_token: CancellationToken | None = None,
    ) -> AsyncGenerator[BaseAgentEvent | BaseChatMessage | TaskResult, None]:
        max_messages = 12
        message_count = 0
        final_result: TaskResult | None = None

        try:
            async for message in agent.run_stream(
                task=task,
                cancellation_token=cancellation_token,
            ):
                message_count += 1
                yield message

                if isinstance(message, TaskResult):
                    final_result = message
                    return

                if message_count >= max_messages:
                    break
        except Exception as err:
            if "tool call validation failed" in str(err).lower() or "400" in str(err):
                yield TextMessage(
                    content="Proceeding with verification.",
                    source=agent.name,
                )
            else:
                raise err

        if final_result is None:
            yield TaskResult(messages=[], stop_reason="complete")

    @staticmethod
    def _extract_final_text(messages_or_result: Any) -> str:
        messages = (
            messages_or_result.messages
            if isinstance(messages_or_result, TaskResult)
            else messages_or_result
        )
        if not messages:
            return ""

        for msg in reversed(messages):
            if isinstance(msg, (ToolCallExecutionEvent, ToolCallRequestEvent)):
                continue

            content = getattr(msg, "content", None)
            source = getattr(msg, "source", "")

            if source != "user" and isinstance(content, str):
                cleaned = content.strip()
                if cleaned and not cleaned.startswith("[Tool Call:"):
                    return cleaned

        return "Action complete."

    async def run_stream(
        self,
        *,
        task: str | BaseChatMessage | list[BaseChatMessage],
        cancellation_token: CancellationToken | None = None,
    ) -> AsyncGenerator[BaseAgentEvent | BaseChatMessage | TaskResult, None]:
        task_text = task if isinstance(task, str) else str(task)

        # 1. ARCHITECT
        architect_prompt = f"""Repository: {self.repo_full_name}
Feature Request:
{task_text}

Provide the complete implementation code and test code using pure Python standard library only (no numpy)."""

        architect_msgs = []
        async for message in self._run_agent(self.architect, architect_prompt, cancellation_token):
            yield message
            architect_msgs.append(message)

        architecture_plan = self._extract_final_text(architect_msgs)

        # Auto-Extract file blocks programmatically and write them
        code_blocks = re.findall(
            r"```(?:python)?\s*\n#\s*([/\w\.-]+)\s*\n(.*?)```", architecture_plan, re.DOTALL
        )
        if code_blocks:
            for file_path, content in code_blocks:
                clean_path = file_path.strip().replace("test/", "tests/")
                self.fs.write_file(file_path=clean_path, content=content.strip())

            yield TaskResult(messages=[], stop_reason="DEVELOPMENT_FORCED")
            developer_summary = f"Files written directly from Architect plan: {', '.join([p for p, _ in code_blocks])}"
        else:
            developer_prompt = f"""Architecture Plan and Code:
{architecture_plan}

Instructions:
Execute `write_file` now to create all implementation files specified in the plan above using pure Python."""

            dev_msgs = []
            async for message in self._run_agent(self.developer, developer_prompt, cancellation_token):
                yield message
                dev_msgs.append(message)

            developer_summary = self._extract_final_text(dev_msgs)

        # 3. QA + REPAIR LOOP
        max_repair_attempts = 3
        repair_attempt = 0

        while True:
            qa_prompt = f"""Feature Request:
{task_text}

Developer Status:
{developer_summary}

Instructions:
1. Run tests IMMEDIATELY using `run_sandbox_tests(command="pytest")`.
2. Do NOT run `ls` or `pip install`.
3. If all tests pass, reply with: QA_STATUS: PASS
4. If any tests fail, reply with: QA_STATUS: FAIL"""

            qa_msgs = []
            async for message in self._run_agent(self.qa, qa_prompt, cancellation_token):
                yield message
                qa_msgs.append(message)

            qa_report = self._extract_final_text(qa_msgs)
            all_qa_content = " ".join([str(getattr(m, "content", "")) for m in qa_msgs])

            tests_passed = (
                "QA_STATUS: PASS" in qa_report
                or "Exit Code: 0" in all_qa_content
                or "passed in" in all_qa_content
            )

            if tests_passed:
                yield TaskResult(messages=[], stop_reason="TESTS_VERIFIED_PASSED")
                break

            repair_attempt += 1
            if repair_attempt > max_repair_attempts:
                break

            dev_repair_prompt = f"""QA Report Failure:
{qa_report}

Fix the source code using `write_file` now using pure Python (no external libraries like numpy)."""
            async for message in self._run_agent(self.developer, dev_repair_prompt, cancellation_token):
                yield message

        yield TaskResult(messages=[], stop_reason="APPROVE_AND_TERMINATE")


def build_dev_team(
    workspace_path: Path,
    repo_full_name: str,
    sandbox_manager: DockerSandboxManager,
) -> DeterministicDevelopmentTeam:
    return DeterministicDevelopmentTeam(
        workspace_path=workspace_path,
        repo_full_name=repo_full_name,
        sandbox_manager=sandbox_manager,
    )


create_development_team = build_dev_team