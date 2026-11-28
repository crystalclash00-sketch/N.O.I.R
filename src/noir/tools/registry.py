"""Central Registry and Dispatcher for N.O.I.R. System Tools."""

from __future__ import annotations

from typing import Dict, List, Any, Optional

from noir.tools.base import BaseTool, ToolResult
from noir.tools.sandbox import PathSandbox
from noir.tools.filesystem import FileReadTool, FileWriteTool, FileListTool, FileSearchTool
from noir.tools.executor import CommandExecuteTool
from noir.tools.system_info import SystemInfoTool


class ToolRegistry:
    """Dispatches tool executions and exposes tool definitions."""

    def __init__(self, sandbox: Optional[PathSandbox] = None):
        self.sandbox = sandbox or PathSandbox()
        self._tools: Dict[str, BaseTool] = {}
        self._register_defaults()

    def _register_defaults(self) -> None:
        """Register the built-in system tools."""
        self.register(FileReadTool(sandbox=self.sandbox))
        self.register(FileWriteTool(sandbox=self.sandbox))
        self.register(FileListTool(sandbox=self.sandbox))
        self.register(FileSearchTool(sandbox=self.sandbox))
        self.register(CommandExecuteTool(sandbox=self.sandbox))
        self.register(SystemInfoTool())

    def register(self, tool: BaseTool) -> None:
        """Add a tool to the registry."""
        self._tools[tool.name] = tool

    def get_tool(self, name: str) -> Optional[BaseTool]:
        """Retrieve tool by name."""
        return self._tools.get(name)

    def list_tools(self) -> List[Dict[str, Any]]:
        """List all registered tools with their schemas and categories."""
        return [t.to_dict() for t in self._tools.values()]

    async def execute_tool(self, tool_name: str, **parameters) -> ToolResult:
        """Execute a tool by name with provided arguments."""
        tool = self.get_tool(tool_name)
        if not tool:
            return ToolResult(success=False, error=f"Tool '{tool_name}' is not registered.")
        return await tool.execute(**parameters)


_default_registry: Optional[ToolRegistry] = None


def get_default_tool_registry() -> ToolRegistry:
    """Return singleton or initialized default ToolRegistry."""
    global _default_registry
    if _default_registry is None:
        _default_registry = ToolRegistry()
    return _default_registry
