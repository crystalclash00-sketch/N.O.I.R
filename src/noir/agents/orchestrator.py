"""Main Orchestrator Agent for N.O.I.R."""

from __future__ import annotations

from typing import Dict, Any
from noir.agents.base import BaseAgent, AgentMetadata


class OrchestratorAgent(BaseAgent):
    """Master agent coordinating overall workflow execution and user interaction."""

    def __init__(self):
        super().__init__(
            AgentMetadata(
                agent_id="orchestrator",
                name="Main Orchestrator",
                role="Master System Coordinator",
                responsibilities=[
                    "Analyze high-level user goals",
                    "Delegate specialized workflows",
                    "Synthesize agent results",
                    "Report consolidated outcomes to the user",
                ],
                permissions=["admin", "delegate", "synthesize"],
            )
        )

    async def run_action(self, action: str, parameters: Dict[str, Any]) -> Dict[str, Any]:
        """Execute orchestrator coordination action."""
        goal = parameters.get("goal", "")
        return {
            "status": "success",
            "agent": self.agent_id,
            "action": action,
            "message": f"Orchestrator processed goal: '{goal}'. Ready for swarm delegation.",
        }
