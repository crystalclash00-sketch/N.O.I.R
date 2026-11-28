"""Execution Guardrails & Security Policies for N.O.I.R. System Tools.

Enforces blacklists, dangerous pattern detection, and permission checks
before permitting OS commands or file operations to execute.
"""

from __future__ import annotations

import re
from typing import Tuple, List


# Patterns that are strictly blocked from automated or autonomous execution
DANGEROUS_COMMAND_PATTERNS = [
    # Windows destructive actions
    r"\bformat\s+[a-zA-Z]:",
    r"\bdiskpart\b",
    r"\bbcdedit\b",
    r"\b(rmdir|rd)\b",
    r"\b(del|erase)\b.*[a-zA-Z]:[\\/]",
    r"\b(del|erase)\b.*/[sS]",
    r"\breg\s+delete\b",
    r"\bshutdown\b",
    r"\bvssadmin\b",
    # Linux / POSIX destructive actions
    r"\brm\s+-[a-zA-Z]*[rfRF]",
    r"\bmkfs\b",
    r"\bdd\s+if=",
    r":\(\)\s*\{",
    # Tampering & credential theft
    r"/etc/shadow",
    r"\bmimikatz\b",
]

# Prohibited sensitive files from being read or written
BLOCKED_FILE_TARGETS = [
    r"id_rsa$",
    r"id_ed25519$",
    r"\.ssh/authorized_keys$",
    r"shadow$",
    r"SAM$",
    r"SYSTEM$",
    r"\.env$",  # Prevent autonomous raw leak of environment credentials
]


class ExecutionGuardrails:
    """Evaluates safety of commands and file operations."""

    @classmethod
    def check_command_safety(cls, command: str) -> Tuple[bool, str]:
        """Verify command against dangerous patterns.

        Returns (is_safe, reason).
        """
        cmd_clean = command.strip().lower()

        for pattern in DANGEROUS_COMMAND_PATTERNS:
            if re.search(pattern, cmd_clean, re.IGNORECASE):
                return False, f"Command matches prohibited high-risk pattern: '{pattern}'"

        return True, "Command passed safety guardrails"

    @classmethod
    def check_file_target_safety(cls, file_path: str) -> Tuple[bool, str]:
        """Check if the target filename is prohibited for security."""
        clean_path = file_path.replace("\\", "/").strip()
        for pattern in BLOCKED_FILE_TARGETS:
            if re.search(pattern, clean_path, re.IGNORECASE):
                return False, f"Access to sensitive target pattern '{pattern}' is prohibited by N.O.I.R. security policy"
        return True, "File target passed safety guardrails"
