"""Central Registry of Specialized Master-of-Experts Agents."""

from __future__ import annotations

from typing import Dict, List, Optional
from noir.agents.base import BaseAgent


class AgentRegistry:
    """Discovers, tracks, and manages N.O.I.R. expert agents."""

    _instance: Optional["AgentRegistry"] = None

    def __init__(self):
        self._agents: Dict[str, BaseAgent] = {}

    @classmethod
    def get_instance(cls) -> "AgentRegistry":
        if cls._instance is None:
            cls._instance = cls()
        return cls._instance

    def register(self, agent: BaseAgent) -> None:
        """Register an expert agent."""
        self._agents[agent.agent_id] = agent

    def get(self, agent_id: str) -> Optional[BaseAgent]:
        """Retrieve an agent by its unique identifier."""
        return self._agents.get(agent_id)

    def list_agents(self) -> List[Dict[str, Any]]:
        """List all registered agents and their responsibilities."""
        return [agent.to_dict() for agent in self._agents.values()]
