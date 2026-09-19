from dataclasses import dataclass
from pathlib import Path
from typing import List, Optional
import tree_sitter_python as tspython
from tree_sitter import Language, Parser, Node


@dataclass  
class CodeChunk:
    file_path: str
    symbol_name: str
    symbol_type: str  # function, class, module_level
    start_line: int
    end_line: int
    content: str

    @property
    def chunk_id(self) -> str:
        return f"{self.file_path}:{self.symbol_name}:{self.start_line}-{self.end_line}"


class ASTCodeParser:
    """Parses source code into structurally valid semantic units via Tree-sitter."""

    def __init__(self):
        self.py_lang = Language(tspython.language())
        self.parser = Parser(self.py_lang)

    def parse_python_file(self, file_path: Path, relative_to: Path) -> List[CodeChunk]:
        rel_str = str(file_path.relative_to(relative_to))
        try:
            code_bytes = file_path.read_bytes()
        except Exception:
            return []

        tree = self.parser.parse(code_bytes)
        root = tree.root_node
        chunks: List[CodeChunk] = []

        def _get_node_text(node: Node) -> str:
            return code_bytes[node.start_byte:node.end_byte].decode("utf-8", errors="replace")

        def _traverse(node: Node, parent_name: Optional[str] = None):
            if node.type in ("function_definition", "async_function_definition"):
                name_node = node.child_by_field_name("name")
                func_name = _get_node_text(name_node) if name_node else "anonymous"
                full_name = f"{parent_name}.{func_name}" if parent_name else func_name

                chunks.append(
                    CodeChunk(
                        file_path=rel_str,
                        symbol_name=full_name,
                        symbol_type="function",
                        start_line=node.start_point.row + 1,
                        end_line=node.end_point.row + 1,
                        content=_get_node_text(node),
                    )
                )
                return  # Do not descend inside inner local defs to avoid tiny noise chunks

            elif node.type == "class_definition":
                name_node = node.child_by_field_name("name")
                cls_name = _get_node_text(name_node) if name_node else "AnonymousClass"

                # Capture top-level class signature and docstring if present
                chunks.append(
                    CodeChunk(
                        file_path=rel_str,
                        symbol_name=cls_name,
                        symbol_type="class",
                        start_line=node.start_point.row + 1,
                        end_line=node.end_point.row + 1,
                        content=_get_node_text(node),
                    )
                )

                # Traverse children inside class body to extract methods
                body_node = node.child_by_field_name("body")
                if body_node:
                    for child in body_node.children:
                        _traverse(child, parent_name=cls_name)
                return

            for child in node.children:
                _traverse(child, parent_name=parent_name)

        _traverse(root)

        # Fallback: If no classes or functions exist, capture entire non-empty file
        if not chunks and code_bytes.strip():
            chunks.append(
                CodeChunk(
                    file_path=rel_str,
                    symbol_name="<module>",
                    symbol_type="module_level",
                    start_line=1,
                    end_line=len(code_bytes.splitlines()),
                    content=code_bytes.decode("utf-8", errors="replace"),
                )
            )

        return chunks


def chunk_repository(self, workspace_path: Path) -> List[CodeChunk]:
        """Walks the workspace directory and chunks all valid Python files."""
        all_chunks: List[CodeChunk] = []
        for file_path in workspace_path.rglob("*.py"):
            # Skip virtual environments, hidden folders, and caches
            if any(part.startswith((".", "venv", "__pycache__", "node_modules")) for part in file_path.parts):
                continue
            all_chunks.extend(self.parse_python_file(file_path, relative_to=workspace_path))
        return all_chunks


# Alias for backward compatibility
ASTCodeChunker = ASTCodeParser