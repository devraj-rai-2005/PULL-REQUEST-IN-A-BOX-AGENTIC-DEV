import os
from pathlib import Path
from typing import Any

IGNORED_DIRS = {".git", ".pytest_cache", "__pycache__", "node_modules", ".venv", "venv"}


class WorkspaceFileSystem:
    def __init__(self, workspace_root: Path):
        self.root = Path(workspace_root).resolve()

    def _resolve(self, target_path: str) -> Path:
        clean_path = target_path.strip().lstrip("/\\")
        resolved = (self.root / clean_path).resolve()
        if not str(resolved).startswith(str(self.root)):
            raise ValueError(f"Access denied: path outside workspace: {target_path}")
        return resolved

    def list_files(self, directory: str = ".", **kwargs: Any) -> str:
        """Lists files in the workspace, ignoring internal git and cache folders."""
        dir_name = kwargs.get("path", directory) or "."
        target_dir = self._resolve(dir_name)
        if not target_dir.exists():
            return f"Directory '{dir_name}' does not exist yet. You can create files in it directly using write_file."

        file_list = []
        for root, dirs, files in os.walk(target_dir):
            # Prune ignored directories in-place so os.walk skips them
            dirs[:] = [d for d in dirs if d not in IGNORED_DIRS and not d.startswith(".")]
            rel_root = Path(root).relative_to(self.root)
            for f in files:
                if not f.startswith("."):
                    file_path = str(rel_root / f).replace("\\", "/")
                    if file_path != ".":
                        file_list.append(file_path)

        return "\n".join(file_list) if file_list else "Workspace contains no source files yet."

    def read_file(self, file_path: str = "", **kwargs: Any) -> str:
        target = kwargs.get("path") or kwargs.get("filepath") or file_path
        if not target:
            return "Error: file_path argument is required."
        resolved = self._resolve(target)
        if not resolved.exists():
            return f"Error: File '{target}' does not exist."
        return resolved.read_text(encoding="utf-8", errors="replace")

    def write_file(self, file_path: str = "", content: str = "", **kwargs: Any) -> str:
        target = kwargs.get("path") or kwargs.get("filepath") or file_path
        file_content = kwargs.get("content", content)

        if not target:
            return "Error: file_path argument is required."

        resolved = self._resolve(target)
        resolved.parent.mkdir(parents=True, exist_ok=True)
        resolved.write_text(file_content, encoding="utf-8")
        return f"Successfully wrote {len(file_content)} characters to {target}."