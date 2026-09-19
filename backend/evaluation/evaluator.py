import ast
from dataclasses import dataclass
from pathlib import Path
from typing import Dict, List


@dataclass
class CodeQualityReport:
    is_valid_syntax: bool
    syntax_errors: List[str]
    total_files_analyzed: int
    functions_defined: int
    classes_defined: int


class CodeEvaluationEngine:
    """Performs static AST inspections and execution outcome scoring."""

    @staticmethod
    def inspect_workspace_syntax(workspace_dir: Path) -> CodeQualityReport:
        errors: List[str] = []
        functions_count = 0
        classes_count = 0
        py_files = list(workspace_dir.rglob("*.py"))

        for file_path in py_files:
            if any(p.startswith((".", "venv", "__pycache__")) for p in file_path.parts):
                continue

            try:
                content = file_path.read_text(encoding="utf-8")
                tree = ast.parse(content, filename=str(file_path))
                for node in ast.walk(tree):
                    if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                        functions_count += 1
                    elif isinstance(node, ast.ClassDef):
                        classes_count += 1
            except SyntaxError as e:
                errors.append(f"{file_path.name}: Line {e.lineno} - {e.msg}")
            except Exception as e:
                errors.append(f"{file_path.name}: {str(e)}")

        return CodeQualityReport(
            is_valid_syntax=len(errors) == 0,
            syntax_errors=errors,
            total_files_analyzed=len(py_files),
            functions_defined=functions_count,
            classes_defined=classes_count,
        )

    @staticmethod
    def calculate_healing_efficiency(
        total_attempts: int,
        final_exit_code: int,
        max_allowed_turns: int,
    ) -> Dict[str, float | bool]:
        """Scores agent performance during self-healing cycles."""
        passed = final_exit_code == 0
        efficiency_score = 0.0
        if passed and total_attempts > 0:
            # Efficiency penalizes excessive turns: 1 attempt = 1.0, max attempts = lower
            efficiency_score = max(0.1, 1.0 - ((total_attempts - 1) / max_allowed_turns))

        return {
            "converged": passed,
            "turns_used": total_attempts,
            "efficiency_score": round(efficiency_score, 2),
        }