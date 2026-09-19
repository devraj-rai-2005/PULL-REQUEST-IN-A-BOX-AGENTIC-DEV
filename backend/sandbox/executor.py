from dataclasses import dataclass
from typing import Optional


@dataclass(frozen=True)
class ExecutionResult:
    """Immutable data record capturing sandbox execution state."""
    exit_code: int
    stdout: str
    stderr: str
    duration_seconds: float
    timed_out: bool = False

    @property
    def is_success(self) -> bool:
        return self.exit_code == 0 and not self.timed_out

    def format_for_agent(self) -> str:
        """Standardized string output to inject into the agent feedback loop."""
        status = "PASSED" if self.is_success else "FAILED"
        return (
            f"=== EXECUTION STATUS: {status} (Exit Code: {self.exit_code}) ===\n"
            f"--- DURATION: {self.duration_seconds:.2f}s | TIMED OUT: {self.timed_out} ---\n"
            f"--- STDOUT ---\n{self.stdout.strip() or '[No standard output]'}\n"
            f"--- STDERR ---\n{self.stderr.strip() or '[No error output]'}\n"
            f"=================================================="
        )


class SandboxExecutionError(Exception):
    """Raised when the sandbox manager encounters an infrastructure error."""
    pass