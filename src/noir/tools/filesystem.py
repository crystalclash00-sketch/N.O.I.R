"""Filesystem Tools for N.O.I.R. Autonomous Ecosystem.

Provides sandboxed, guardrailed file reading, writing, listing, and searching.
"""

from __future__ import annotations

import os
from pathlib import Path
from typing import Dict, Any, List, Optional

from noir.tools.base import BaseTool, ToolMetadata, ToolResult
from noir.tools.sandbox import PathSandbox
from noir.tools.guardrails import ExecutionGuardrails


class FileReadTool(BaseTool):
    """Safely reads the contents of a file within the sandbox."""

    def __init__(self, sandbox: Optional[PathSandbox] = None):
        super().__init__(
            ToolMetadata(
                name="file_read",
                description="Read UTF-8 text contents from a sandboxed file.",
                category="filesystem",
                required_permissions=["file:read"],
                parameters_schema={
                    "path": {"type": "string", "description": "Relative or absolute path to read", "required": True},
                    "max_bytes": {"type": "integer", "description": "Max bytes to read (default 1MB)", "required": False},
                },
            )
        )
        self.sandbox = sandbox or PathSandbox()

    async def execute(self, path: str, max_bytes: int = 1048576, **kwargs) -> ToolResult:
        is_safe, reason = ExecutionGuardrails.check_file_target_safety(path)
        if not is_safe:
            return ToolResult(success=False, error=reason)

        try:
            valid_path = self.sandbox.validate_path(path)
            if not valid_path.is_file():
                return ToolResult(success=False, error=f"Target '{path}' is not a valid file.")

            content = valid_path.read_text(encoding="utf-8", errors="replace")[:max_bytes]
            return ToolResult(
                success=True,
                data={
                    "path": str(valid_path),
                    "size_bytes": len(content.encode("utf-8")),
                    "content": content,
                },
            )
        except Exception as e:
            return ToolResult(success=False, error=str(e))


class FileWriteTool(BaseTool):
    """Safely writes or overwrites a file within the sandbox."""

    def __init__(self, sandbox: Optional[PathSandbox] = None):
        super().__init__(
            ToolMetadata(
                name="file_write",
                description="Write UTF-8 text contents to a file within the sandbox.",
                category="filesystem",
                required_permissions=["file:write"],
                parameters_schema={
                    "path": {"type": "string", "description": "Target file path", "required": True},
                    "content": {"type": "string", "description": "Content to write", "required": True},
                },
            )
        )
        self.sandbox = sandbox or PathSandbox()

    async def execute(self, path: str, content: str, **kwargs) -> ToolResult:
        is_safe, reason = ExecutionGuardrails.check_file_target_safety(path)
        if not is_safe:
            return ToolResult(success=False, error=reason)

        try:
            valid_path = self.sandbox.validate_path(path, allow_creation=True)
            valid_path.parent.mkdir(parents=True, exist_ok=True)
            valid_path.write_text(content, encoding="utf-8")
            return ToolResult(
                success=True,
                data={
                    "path": str(valid_path),
                    "bytes_written": len(content.encode("utf-8")),
                },
            )
        except Exception as e:
            return ToolResult(success=False, error=str(e))


class FileListTool(BaseTool):
    """Lists files and directories within a sandboxed directory."""

    def __init__(self, sandbox: Optional[PathSandbox] = None):
        super().__init__(
            ToolMetadata(
                name="file_list",
                description="List files and subdirectories within a sandboxed directory.",
                category="filesystem",
                required_permissions=["file:read"],
                parameters_schema={
                    "path": {"type": "string", "description": "Directory path to list", "required": False},
                },
            )
        )
        self.sandbox = sandbox or PathSandbox()

    async def execute(self, path: str = ".", **kwargs) -> ToolResult:
        try:
            valid_path = self.sandbox.validate_path(path)
            if not valid_path.is_dir():
                return ToolResult(success=False, error=f"Target '{path}' is not a directory.")

            entries = []
            for item in valid_path.iterdir():
                entries.append({
                    "name": item.name,
                    "is_directory": item.is_dir(),
                    "size_bytes": item.stat().st_size if item.is_file() else 0,
                })
            return ToolResult(success=True, data={"directory": str(valid_path), "entries": entries, "count": len(entries)})
        except Exception as e:
            return ToolResult(success=False, error=str(e))


class FileSearchTool(BaseTool):
    """Searches for files matching a pattern within the sandbox."""

    def __init__(self, sandbox: Optional[PathSandbox] = None):
        super().__init__(
            ToolMetadata(
                name="file_search",
                description="Recursively search for files matching a glob pattern.",
                category="filesystem",
                required_permissions=["file:read"],
                parameters_schema={
                    "pattern": {"type": "string", "description": "Glob pattern e.g. *.py", "required": True},
                    "directory": {"type": "string", "description": "Root directory to search", "required": False},
                },
            )
        )
        self.sandbox = sandbox or PathSandbox()

    async def execute(self, pattern: str, directory: str = ".", max_results: int = 50, **kwargs) -> ToolResult:
        try:
            valid_path = self.sandbox.validate_path(directory)
            matches = []
            for item in valid_path.rglob(pattern):
                if len(matches) >= max_results:
                    break
                matches.append(str(item.relative_to(valid_path)))
            return ToolResult(success=True, data={"matches": matches, "count": len(matches)})
        except Exception as e:
            return ToolResult(success=False, error=str(e))
