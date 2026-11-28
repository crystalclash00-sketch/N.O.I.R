"""Planner Agent for decomposing user goals into Swarm TaskDAGs."""

from __future__ import annotations

from typing import Dict, Any
from noir.agents.base import BaseAgent, AgentMetadata
from noir.swarm.dag import TaskDAG


class PlannerAgent(BaseAgent):
    """Decomposes complex objectives into atomic, dependency-aware TaskDAGs."""

    def __init__(self):
        super().__init__(
            AgentMetadata(
                agent_id="planner",
                name="Planner Agent",
                role="Strategic Task Decomposition Specialist",
                responsibilities=[
                    "Break down user objectives into atomic tasks",
                    "Identify inter-task dependencies",
                    "Construct and validate TaskDAG graphs",
                    "Optimize execution sequence for concurrency",
                ],
                permissions=["plan", "dag_builder"],
            )
        )

    async def run_action(self, action: str, parameters: Dict[str, Any]) -> Dict[str, Any]:
        """Generate a TaskDAG based on user objective."""
        objective = parameters.get("objective", "Execute project")
        dag = self.create_standard_plan(objective)
        return {
            "status": "success",
            "agent": self.agent_id,
            "action": action,
            "dag": dag.to_dict(),
        }

    def create_standard_plan(self, objective: str) -> TaskDAG:
        """Create a standard multi-stage execution DAG."""
        dag = TaskDAG()
        # Node 1: Research
        dag.add_node(
            node_id="task_1_research",
            agent_id="researcher",
            action="gather_context",
            parameters={"topic": objective},
            depends_on=[],
        )
        # Node 2: Architecture Design (depends on Node 1)
        dag.add_node(
            node_id="task_2_architect",
            agent_id="architect",
            action="design_system",
            parameters={"requirements": objective},
            depends_on=["task_1_research"],
        )
        # Node 3: Coding (depends on Node 2)
        dag.add_node(
            node_id="task_3_code",
            agent_id="coder",
            action="implement_modules",
            parameters={"spec": objective},
            depends_on=["task_2_architect"],
        )
        # Node 4: Quality Assurance (depends on Node 3)
        dag.add_node(
            node_id="task_4_qa",
            agent_id="qa",
            action="verify_implementation",
            parameters={"target": objective},
            depends_on=["task_3_code"],
        )
        dag.validate()
        return dag
