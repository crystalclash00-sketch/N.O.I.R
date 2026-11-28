"""Safe Command Execution Tool for N.O.I.R.

Executes system shell commands within strict timeouts, environment isolation,
and guardrail safety checks.
"""

from __future__ import annotations

import os
import sys
import asyncio
from pathlib import Path
from typing import Dict, Any, Optional

from noir.tools.base import BaseTool, ToolMetadata, ToolResult
from noir.tools.guardrails import ExecutionGuardrails
from noir.tools.sandbox import PathSandbox


class CommandExecuteTool(BaseTool):
    """Executes validated shell commands with timeout and output capture."""

    def __init__(self, sandbox: Optional[PathSandbox] = None):
        super().__init__(
            ToolMetadata(
                name="cmd_exec",
                description="Safely execute a shell command with timeout and output capture.",
                category="execution",
                required_permissions=["cmd:execute"],
                parameters_schema={
                    "command": {"type": "string", "description": "Shell command to run", "required": True},
                    "cwd": {"type": "string", "description": "Working directory (must be sandboxed)", "required": False},
                    "timeout_seconds": {"type": "integer", "description": "Max execution time (default 15s, max 60s)", "required": False},
                },
            )
        )
        self.sandbox = sandbox or PathSandbox()

    async def execute(
        self,
        command: str,
        cwd: Optional[str] = None,
        timeout_seconds: int = 15,
        **kwargs,
    ) -> ToolResult:
        # 1. Guardrail Safety Check
        is_safe, reason = ExecutionGuardrails.check_command_safety(command)
        if not is_safe:
            return ToolResult(success=False, error=f"Guardrail Blocked: {reason}")

        # 2. Validate Working Directory
        try:
            exec_cwd = self.sandbox.validate_path(cwd or ".")
        except Exception as e:
            return ToolResult(success=False, error=f"Invalid working directory: {e}")

        # 3. Timeout bounds (1 to 60 seconds)
        effective_timeout = max(1, min(60, timeout_seconds))

        # 4. Environment Sanitization
        sanitized_env = dict(os.environ)
        # Strip potential sensitive API tokens from subprocess environment
        sensitive_keys = [k for k in sanitized_env if any(s in k.upper() for s in ("KEY", "SECRET", "TOKEN", "PASSWORD"))]
        for k in sensitive_keys:
            sanitized_env.pop(k, None)

        try:
            # Execute subprocess asynchronously
            proc = await asyncio.create_subprocess_shell(
                command,
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE,
                cwd=str(exec_cwd),
                env=sanitized_env,
            )

            try:
                stdout_data, stderr_data = await asyncio.wait_for(
                    proc.communicate(),
                    timeout=effective_timeout,
                )
            except asyncio.TimeoutError:
                try:
                    proc.kill()
                    await proc.wait()
                except Exception:
                    pass
                return ToolResult(
                    success=False,
                    error=f"Command timed out after {effective_timeout} seconds.",
                )

            stdout_str = stdout_data.decode("utf-8", errors="replace")[:32768]
            stderr_str = stderr_data.decode("utf-8", errors="replace")[:32768]
            exit_code = proc.returncode

            return ToolResult(
                success=(exit_code == 0),
                data={
                    "command": command,
                    "exit_code": exit_code,
                    "stdout": stdout_str,
                    "stderr": stderr_str,
                },
                error=stderr_str if exit_code != 0 and not stdout_str else None,
            )

        except Exception as e:
            return ToolResult(success=False, error=str(e))
