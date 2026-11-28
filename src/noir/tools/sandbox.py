"""Path Sandboxing for N.O.I.R. System Tools.

Enforces strict boundary constraints preventing directory traversal attacks
and unauthorized host filesystem access.
"""

from __future__ import annotations

import os
from pathlib import Path
from typing import Optional, List


class PathSandbox:
    """Validates and confines file system paths to authorized root directories."""

    def __init__(self, allowed_roots: Optional[List[Path]] = None):
        if allowed_roots:
            self.allowed_roots = [r.resolve() for r in allowed_roots]
        else:
            # Default root: ~/.noir and current working directory
            from noir.core.config import get_noir_home
            cwd = Path.cwd().resolve()
            noir_home = get_noir_home().resolve()
            self.allowed_roots = [cwd, noir_home]

    def add_allowed_root(self, root: Path) -> None:
        """Add an authorized root boundary."""
        self.allowed_roots.append(root.resolve())

    def validate_path(self, target_path: str | Path, allow_creation: bool = False) -> Path:
        """Resolve target path and verify it is strictly contained within an allowed root.

        Raises PermissionError if path attempts traversal or lies outside boundaries.
        """
        p = Path(target_path).expanduser()
        resolved = p.resolve()

        # If path does not exist but is to be created, check parent directory
        check_path = resolved if resolved.exists() or not allow_creation else resolved.parent

        is_allowed = False
        for root in self.allowed_roots:
            try:
                # Check if resolved path is relative to root
                check_path.relative_to(root)
                is_allowed = True
                break
            except ValueError:
                continue

        if not is_allowed:
            raise PermissionError(
                f"Access Denied: Path '{target_path}' resolves to '{resolved}', "
                f"which lies outside authorized sandbox roots: {[str(r) for r in self.allowed_roots]}"
            )

        return resolved
