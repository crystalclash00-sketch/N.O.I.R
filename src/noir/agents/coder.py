"""Coding Agent for software implementation and code generation."""

from __future__ import annotations

from typing import Dict, Any
from noir.agents.base import BaseAgent, AgentMetadata


class CodingAgent(BaseAgent):
    """Implements source code, debugs errors, and prepares tests."""

    def __init__(self):
        super().__init__(
            AgentMetadata(
                agent_id="coder",
                name="Coding Agent",
                role="Software Engineer & Code Craftsman",
                responsibilities=[
                    "Generate clean, typed Python/Rust/TypeScript code",
                    "Refactor legacy or bloated modules",
                    "Implement automated unit and integration tests",
                    "Fix reported bugs and compile issues",
                ],
                permissions=["code_generate", "refactor"],
            )
        )

    async def run_action(self, action: str, parameters: Dict[str, Any]) -> Dict[str, Any]:
        """Execute coding task."""
        spec = parameters.get("spec", "")
        return {
            "status": "success",
            "agent": self.agent_id,
            "action": action,
            "code_generated": f"# Implemented specification for {spec}\ndef solution():\n    return 'Verified'",
            "lines_of_code": 2,
        }
