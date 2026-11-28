"""N.O.I.R. Master-of-Experts Agents Package."""

from noir.agents.base import BaseAgent, AgentMetadata
from noir.agents.registry import AgentRegistry
from noir.agents.orchestrator import OrchestratorAgent
from noir.agents.planner import PlannerAgent
from noir.agents.researcher import ResearchAgent
from noir.agents.coder import CodingAgent
from noir.agents.architect import SoftwareArchitectAgent
from noir.agents.qa import QualityAssuranceAgent


def get_default_agent_registry() -> AgentRegistry:
    """Instantiate and populate the central agent registry with core experts."""
    registry = AgentRegistry()
    registry.register(OrchestratorAgent())
    registry.register(PlannerAgent())
    registry.register(ResearchAgent())
    registry.register(CodingAgent())
    registry.register(SoftwareArchitectAgent())
    registry.register(QualityAssuranceAgent())
    return registry


__all__ = [
    "BaseAgent",
    "AgentMetadata",
    "AgentRegistry",
    "OrchestratorAgent",
    "PlannerAgent",
    "ResearchAgent",
    "CodingAgent",
    "SoftwareArchitectAgent",
    "QualityAssuranceAgent",
    "get_default_agent_registry",
]
