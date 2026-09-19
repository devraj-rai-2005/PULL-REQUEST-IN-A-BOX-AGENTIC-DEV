from pathlib import Path
import pytest
from backend.rag.parser import ASTCodeParser


def test_tree_sitter_python_ast_extraction(tmp_path: Path):
    parser = ASTCodeParser()
    sample_code = (
        "class MetricsTracker:\n"
        "    def __init__(self, metric_id: str):\n"
        "        self.metric_id = metric_id\n\n"
        "    def increment(self, amount: int = 1) -> int:\n"
        "        return amount\n\n"
        "async def process_event(event_name: str):\n"
        "    pass\n"
    )

    py_file = tmp_path / "metrics.py"
    py_file.write_text(sample_code)

    chunks = parser.parse_python_file(py_file, relative_to=tmp_path)
    symbols = {c.symbol_name for c in chunks}

    # Verify class and member methods are resolved by AST
    assert "MetricsTracker" in symbols
    assert "MetricsTracker.increment" in symbols
    assert "MetricsTracker.__init__" in symbols
    assert "process_event" in symbols

    # Verify types
    class_chunk = next(c for c in chunks if c.symbol_name == "MetricsTracker")
    assert class_chunk.symbol_type == "class"

    func_chunk = next(c for c in chunks if c.symbol_name == "process_event")
    assert func_chunk.symbol_type == "function"