"""Base tool interfaces and definitions for N.O.I.R. Autonomous Tools."""

from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Dict, Any, Optional
from dataclasses import dataclass, field


@dataclass
class ToolResult:
    """Standardized tool execution outcome."""
    success: bool
    data: Any = None
    error: Optional[str] = None

    def to_dict(self) -> Dict[str, Any]:
        return {
            "success": self.success,
            "data": self.data,
            "error": self.error,
        }


@dataclass
class ToolMetadata:
    """Metadata describing a system tool's capabilities and parameters."""
    name: str
    description: str
    category: str
    required_permissions: list[str] = field(default_factory=list)
    parameters_schema: Dict[str, Any] = field(default_factory=dict)


class BaseTool(ABC):
    """Abstract Base Class for all autonomous system tools."""

    def __init__(self, metadata: ToolMetadata):
        self.metadata = metadata

    @property
    def name(self) -> str:
        return self.metadata.name

    @abstractmethod
    async def execute(self, **kwargs) -> ToolResult:
        """Execute the tool logic with validated keyword arguments."""
        pass

    def to_dict(self) -> Dict[str, Any]:
        return {
            "name": self.metadata.name,
            "description": self.metadata.description,
            "category": self.metadata.category,
            "required_permissions": self.metadata.required_permissions,
            "parameters_schema": self.metadata.parameters_schema,
        }
