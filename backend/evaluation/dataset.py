from dataclasses import dataclass
from typing import Dict, List


@dataclass(frozen=True)
class EvaluationTask:
    task_id: str
    title: str
    specification: str
    initial_files: Dict[str, str]
    expected_test_command: str
    max_allowed_turns: int = 5


EVALUATION_BENCHMARK_SUITE: List[EvaluationTask] = [
    EvaluationTask(
        task_id="task-001-slugify",
        title="Add string slugify utility with test coverage",
        specification=(
            "Create a module `utils/slug.py` containing a function `slugify(text: str) -> str`. "
            "It must convert uppercase characters to lowercase, replace whitespace with hyphens, "
            "and remove non-alphanumeric characters (except hyphens). "
            "Provide unit tests in `tests/test_slug.py` covering punctuation and multiple consecutive spaces."
        ),
        initial_files={
            "utils/__init__.py": "",
            "tests/__init__.py": "",
        },
        expected_test_command="pytest tests/test_slug.py -v",
        max_allowed_turns=4,
    ),
    EvaluationTask(
        task_id="task-002-cache-decorator",
        title="Implement in-memory TTL memoization decorator",
        specification=(
            "Create a module `utils/memoize.py` providing a decorator `ttl_cache(seconds: float)`. "
            "The decorator should cache function returns for the specified TTL duration. "
            "Provide comprehensive tests in `tests/test_memoize.py` checking cache hit and cache expiration."
        ),
        initial_files={
            "utils/__init__.py": "",
            "tests/__init__.py": "",
        },
        expected_test_command="pytest tests/test_memoize.py -v",
        max_allowed_turns=5,
    ),
]