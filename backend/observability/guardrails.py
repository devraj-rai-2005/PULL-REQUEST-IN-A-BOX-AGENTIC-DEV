import re
from typing import List, Tuple

# Blacklisted shell patterns and destructive commands
BLOCKED_PATTERNS: List[re.Pattern] = [
    re.compile(r"rm\s+(-[a-zA-Z]*r[a-zA-Z]*f?|-f[a-zA-Z]*r)\s+/(.*)?", re.IGNORECASE),  # rm -rf /
    re.compile(r":\(\)\s*\{\s*:\s*\|\s*:\s*&\s*\}\s*;\s*:", re.IGNORECASE),               # Fork bomb
    re.compile(r"curl\s+.*\|\s*bash", re.IGNORECASE),                                       # Pipe to bash
    re.compile(r"wget\s+.*\|\s*bash", re.IGNORECASE),
    re.compile(r">\s*/dev/sd[a-z]", re.IGNORECASE),                                         # Raw disk write
    re.compile(r"mkfs", re.IGNORECASE),
    re.compile(r"env\s*\|\s*grep", re.IGNORECASE),                                         # Secret snooping
    re.compile(r"/etc/shadow", re.IGNORECASE),
]


class CommandGuardrail:
    """Pre-execution security filter to inspect agent bash commands."""

    @classmethod
    def validate_command(cls, command: str) -> Tuple[bool, str]:
        """
        Scans a shell command.
        Returns: (is_safe: bool, reason: str)
        """
        cleaned = command.strip()

        if not cleaned:
            return False, "Command cannot be empty."

        for pattern in BLOCKED_PATTERNS:
            if pattern.search(cleaned):
                return False, f"Security Violation: Command matched restricted pattern '{pattern.pattern}'."

        return True, "Safe"