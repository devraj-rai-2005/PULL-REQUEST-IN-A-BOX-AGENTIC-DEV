import pytest
from pathlib import Path
from unittest.mock import AsyncMock, MagicMock

from backend.agents.team import build_dev_team
from backend.sandbox.executor import ExecutionResult
from backend.sandbox.manager import DockerSandboxManager


@pytest.fixture
def mock_sandbox(tmp_path: Path):
    manager = MagicMock(spec=DockerSandboxManager)
    manager.workspace_path = tmp_path
    manager.execute_command = AsyncMock(
        return_value=ExecutionResult(
            exit_code=0,
            stdout="1 passed in 0.04s",
            stderr="",
            duration_seconds=0.04,
            timed_out=False,
        )
    )
    return manager


def test_dev_team_assembly(tmp_path: Path, mock_sandbox):
    team = build_dev_team(
        workspace_path=tmp_path,
        repo_full_name="testowner/testrepo",
        sandbox_manager=mock_sandbox,
    )

    # Verify 4 personas are wired
    participant_names = [agent.name for agent in team._participants]
    assert "SoftwareArchitect" in participant_names
    assert "SoftwareEngineer" in participant_names
    assert "QAEngineer" in participant_names
    assert "CodeReviewer" in participant_names

    # Verify Developer agent has file tools
    dev_agent = next(a for a in team._participants if a.name == "SoftwareEngineer")
    dev_tool_names = [t.name for t in dev_agent._tools]
    assert "write_file" in dev_tool_names
    assert "read_file" in dev_tool_names

    # Verify QA agent has sandbox execution tool
    qa_agent = next(a for a in team._participants if a.name == "QAEngineer")
    qa_tool_names = [t.name for t in qa_agent._tools]