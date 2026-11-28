"""Directed Acyclic Graph (DAG) Task Representation for N.O.I.R. Swarm."""

from __future__ import annotations

from typing import List, Dict, Any, Set, Optional
from dataclasses import dataclass, field, asdict


@dataclass
class TaskNode:
    node_id: str
    agent_id: str
    action: str
    parameters: Dict[str, Any] = field(default_factory=dict)
    depends_on: List[str] = field(default_factory=list)
    status: str = "pending"  # pending, running, completed, failed, cancelled
    result: Optional[Any] = None
    error: Optional[str] = None


class TaskDAG:
    """Manages a dependency graph of subtasks for parallel swarm execution."""

    def __init__(self):
        self.nodes: Dict[str, TaskNode] = {}

    def add_node(
        self,
        node_id: str,
        agent_id: str,
        action: str,
        parameters: Optional[Dict[str, Any]] = None,
        depends_on: Optional[List[str]] = None,
    ) -> TaskNode:
        """Add a task node to the DAG."""
        node = TaskNode(
            node_id=node_id,
            agent_id=agent_id,
            action=action,
            parameters=parameters or {},
            depends_on=depends_on or [],
        )
        self.nodes[node_id] = node
        return node

    def validate(self) -> bool:
        """Verify the DAG is free of cycles and missing dependencies."""
        for node_id, node in self.nodes.items():
            for dep in node.depends_on:
                if dep not in self.nodes:
                    raise ValueError(f"Task node '{node_id}' depends on missing node '{dep}'.")

        # Cycle detection via topological sort
        in_degree = {n: len(node.depends_on) for n, node in self.nodes.items()}
        queue = [n for n, deg in in_degree.items() if deg == 0]
        visited = 0

        while queue:
            curr = queue.pop(0)
            visited += 1
            for n, node in self.nodes.items():
                if curr in node.depends_on:
                    in_degree[n] -= 1
                    if in_degree[n] == 0:
                        queue.append(n)

        if visited != len(self.nodes):
            raise ValueError("Cycle detected in Swarm Task DAG.")
        return True

    def get_ready_nodes(self, completed_node_ids: Set[str]) -> List[TaskNode]:
        """Return task nodes ready for execution (all dependencies satisfied)."""
        ready = []
        for node in self.nodes.values():
            if node.status == "pending" and node.node_id not in completed_node_ids:
                if all(dep in completed_node_ids for dep in node.depends_on):
                    ready.append(node)
        return ready

    def to_dict(self) -> Dict[str, Any]:
        """Serialize DAG to dictionary."""
        return {
            "nodes": [asdict(n) for n in self.nodes.values()],
            "total_nodes": len(self.nodes),
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "TaskDAG":
        """Reconstruct DAG from dictionary."""
        dag = cls()
        for nd in data.get("nodes", []):
            dag.add_node(
                node_id=nd["node_id"],
                agent_id=nd["agent_id"],
                action=nd["action"],
                parameters=nd.get("parameters", {}),
                depends_on=nd.get("depends_on", []),
            )
        return dag
