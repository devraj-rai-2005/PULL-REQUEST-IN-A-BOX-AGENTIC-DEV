from pathlib import Path
import pytest

from backend.evaluation.dataset import EVALUATION_BENCHMARK_SUITE, EvaluationTask
from backend.evaluation.evaluator import CodeEvaluationEngine
from backend.sandbox.executor import ExecutionResult
from backend.sandbox.manager import DockerSandboxManager


def test_code_evaluation_engine_syntax_inspection(tmp_path: Path):
    # Setup valid files
    valid_file = tmp_path / "valid.py"
    valid_file.write_text(
        "def compute_total(a: int, b: int) -> int:\n"
        "    return a + b\n\n"
        "class Order:\n"
        "    pass\n"
    )

    report = CodeEvaluationEngine.inspect_workspace_syntax(tmp_path)
    assert report.is_valid_syntax is True
    assert report.functions_defined == 1
    assert report.classes_defined == 1
    assert len(report.syntax_errors) == 0

    # Introduce a file with a deliberate syntax error
    broken_file = tmp_path / "broken.py"
    broken_file.write_text("def broken_syntax(:\n    return False\n")

    report_broken = CodeEvaluationEngine.inspect_workspace_syntax(tmp_path)
    assert report_broken.is_valid_syntax is False
    assert len(report_broken.syntax_errors) == 1
    assert "broken.py" in report_broken.syntax_errors[0]


def test_healing_efficiency_scoring():
    # Converged in 1 turn (optimal)
    score_opt = CodeEvaluationEngine.calculate_healing_efficiency(
        total_attempts=1, final_exit_code=0, max_allowed_turns=5
    )
    assert score_opt["converged"] is True
    assert score_opt["efficiency_score"] == 1.0

    # Converged on the 3rd turn
    score_mid = CodeEvaluationEngine.calculate_healing_efficiency(
        total_attempts=3, final_exit_code=0, max_allowed_turns=5
    )
    assert score_mid["converged"] is True
    assert score_mid["efficiency_score"] == 0.6

    # Failed to converge
    score_fail = CodeEvaluationEngine.calculate_healing_efficiency(
        total_attempts=5, final_exit_code=1, max_allowed_turns=5
    )
    assert score_fail["converged"] is False
    assert score_fail["efficiency_score"] == 0.0


@pytest.mark.asyncio
async def test_self_healing_execution_simulation(tmp_path: Path):
    """
    Simulates a self-healing cycle:
    1. Initial code fails the test assertion.
    2. Patch is applied (simulating the developer agent taking test feedback).
    3. Test suite rerun passes with exit code 0.
    """
    ws = tmp_path / "healing_sim"
    ws.mkdir()

    # Step 1: Write buggy implementation and strict test
    impl_path = ws / "math_lib.py"
    impl_path.write_text("def multiply(a, b):\n    return a + b  # Bug: returns addition instead\n")

    test_path = ws / "test_math.py"
    test_path.write_text(
        "from math_lib import multiply\n\n"
        "def test_multiply():\n"
        "    assert multiply(3, 4) == 12\n"
    )

    manager = DockerSandboxManager(workspace_path=ws)
    try:
        manager.start_sandbox()

        # Turn 1: Run test -> Expect failure
        res_turn1 = await manager.execute_command("pytest test_math.py")
        assert res_turn1.exit_code != 0
        assert "assert 7 == 12" in res_turn1.stdout or "FAILED" in res_turn1.stdout

        # Simulated Agent Action: Fix buggy code based on traceback
        impl_path.write_text("def multiply(a, b):\n    return a * b\n")

        # Turn 2: Rerun test -> Expect success
        res_turn2 = await manager.execute_command("pytest test_math.py")
        assert res_turn2.exit_code == 0
        assert "1 passed" in res_turn2.stdout

        # Verify efficiency metrics
        eval_metrics = CodeEvaluationEngine.calculate_healing_efficiency(
            total_attempts=2, final_exit_code=res_turn2.exit_code, max_allowed_turns=4
        )
        assert eval_metrics["converged"] is True
        assert eval_metrics["turns_used"] == 2
    finally:
        manager.stop_and_cleanup()


def test_benchmark_suite_integrity():
    assert len(EVALUATION_BENCHMARK_SUITE) >= 2
    for task in EVALUATION_BENCHMARK_SUITE:
        assert isinstance(task, EvaluationTask)
        assert task.task_id.startswith("task-")
        assert len(task.specification) > 20
        assert task.expected_test_command.startswith("pytest")