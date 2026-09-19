import pytest
from pathlib import Path
from backend.sandbox.manager import DockerSandboxManager


@pytest.fixture
def sandbox_workspace(tmp_path: Path):
    ws = tmp_path / "test_ws"
    ws.mkdir()
    # Write a tiny Python module and a passing test file
    (ws / "calc.py").write_text("def add(a, b):\n    return a + b\n")
    (ws / "test_calc.py").write_text(
        "from calc import add\n\n"
        "def test_add():\n"
        "    assert add(2, 3) == 5\n\n"
        "def test_failure():\n"
        "    assert add(2, 2) == 4\n"
    )
    return ws


@pytest.mark.asyncio
async def test_sandbox_passing_execution(sandbox_workspace: Path):
    manager = DockerSandboxManager(workspace_path=sandbox_workspace)
    try:
        manager.start_sandbox()
        result = await manager.execute_command("pytest test_calc.py -v")
        assert result.exit_code == 0
        assert result.is_success is True
        assert "2 passed" in result.stdout
    finally:
        manager.stop_and_cleanup()


@pytest.mark.asyncio
async def test_sandbox_failing_execution(sandbox_workspace: Path):
    # Overwrite test with a deliberate assertion failure
    (sandbox_workspace / "test_calc.py").write_text(
        "from calc import add\n\n"
        "def test_broken():\n"
        "    assert add(1, 1) == 99\n"
    )

    manager = DockerSandboxManager(workspace_path=sandbox_workspace)
    try:
        manager.start_sandbox()
        result = await manager.execute_command("pytest test_calc.py")
        assert result.exit_code != 0
        assert result.is_success is False
        assert "assert 2 == 99" in result.stdout or "FAILED" in result.stdout
    finally:
        manager.stop_and_cleanup()


@pytest.mark.asyncio
async def test_sandbox_timeout_handling(sandbox_workspace: Path):
    manager = DockerSandboxManager(workspace_path=sandbox_workspace)
    try:
        manager.start_sandbox()
        # Sleep for 4 seconds with a 1-second timeout
        result = await manager.execute_command("sleep 4", timeout=1)
        assert result.timed_out is True
        assert result.exit_code == -1
    finally:
        manager.stop_and_cleanup()