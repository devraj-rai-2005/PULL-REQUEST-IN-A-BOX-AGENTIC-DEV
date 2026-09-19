from pathlib import Path
from typing import Union


class PathJailViolation(Exception):
    """Raised when an operation attempts to escape the root sandbox directory."""
    pass


class ScopedPathJail:
    """Validates and enforces that file paths remain jailed within a workspace boundary."""

    def __init__(self, root_dir: Union[str, Path]):
        self.root_dir = Path(root_dir).resolve()

    def resolve_safe(self, user_path: Union[str, Path]) -> Path:
        """
        Resolves a user-provided relative path and confirms it resides strictly
        inside the root directory. Resolves symlinks prior to boundary check.
        """
        raw_target = (self.root_dir / user_path).resolve()

        # Ensure target is not the root itself if root is forbidden to overwrite,
        # and strictly assert prefix containment
        try:
            raw_target.relative_to(self.root_dir)
        except ValueError:
            raise PathJailViolation(
                f"Security alert: Path traversal attempt detected. Target '{user_path}' "
                f"resolves to '{raw_target}', which is outside the workspace root."
            )

        return raw_target