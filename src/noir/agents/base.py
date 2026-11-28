"""Abstract Base Agent protocol for N.O.I.R. Master-of-Experts."""

from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Dict, List, Any, Optional
from dataclasses import dataclass, field


@dataclass
class AgentMetadata:
    agent_id: str
    name: str
    role: str
    responsibilities: List[str]
    permissions: List[str] = field(default_factory=list)
    execution_limit_seconds: int = 120


class BaseAgent(ABC):
    """Abstract protocol for specialized N.O.I.R. expert agents."""

    def __init__(self, metadata: AgentMetadata):
        self.metadata = metadata

    @property
    def agent_id(self) -> str:
        return self.metadata.agent_id

    @property
    def name(self) -> str:
        return self.metadata.name

    @property
    def role(self) -> str:
        return self.metadata.role

    def can_execute(self, action: str) -> bool:
        """Check if action falls within agent's authorized capabilities."""
        return True

    @abstractmethod
    async def run_action(self, action: str, parameters: Dict[str, Any]) -> Dict[str, Any]:
        """Execute a specialized task node within the agent's domain."""
        pass

    def to_dict(self) -> Dict[str, Any]:
        """Return agent metadata summary."""
        return {
            "agent_id": self.metadata.agent_id,
            "name": self.metadata.name,
            "role": self.metadata.role,
            "responsibilities": self.metadata.responsibilities,
            "permissions": self.metadata.permissions,
        }
