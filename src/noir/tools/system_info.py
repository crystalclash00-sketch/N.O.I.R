"""System Diagnostics & Resource Inspection Tool for N.O.I.R."""

from __future__ import annotations

import sys
import platform
from typing import Dict, Any

from noir.tools.base import BaseTool, ToolMetadata, ToolResult
from noir.core.health import get_system_health


class SystemInfoTool(BaseTool):
    """Gathers real-time OS metrics, hardware utilization, and environment health."""

    def __init__(self):
        super().__init__(
            ToolMetadata(
                name="system_info",
                description="Retrieve host system health, CPU, RAM, disk, and OS details.",
                category="system",
                required_permissions=["system:read"],
                parameters_schema={},
            )
        )

    async def execute(self, **kwargs) -> ToolResult:
        try:
            health = get_system_health()
            info = {
                "os": platform.system(),
                "os_release": platform.release(),
                "architecture": platform.machine(),
                "python_version": sys.version.split()[0],
                "cpu_percent": health.get("cpu_percent", 0.0),
                "ram": health.get("ram", {}),
                "disk": health.get("disk_c", {}),
                "status": health.get("status", "healthy"),
            }
            return ToolResult(success=True, data=info)
        except Exception as e:
            return ToolResult(success=False, error=str(e))
