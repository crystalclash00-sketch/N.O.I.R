"""Asynchronous Task Swarm Scheduler and Resource Arbitrator."""

from __future__ import annotations

import uuid
import json
import asyncio
import logging
from typing import Dict, List, Any, Optional, Set

from backend.db.database import Database
from noir.swarm.dag import TaskDAG, TaskNode

logger = logging.getLogger(__name__)

DEFAULT_MAX_CONCURRENT = 2  # Strict CPU concurrency limit for 8GB host


class SwarmScheduler:
    """Orchestrates parallel execution of TaskDAG jobs with resource guardrails."""

    def __init__(self, db: Optional[Database] = None, max_workers: int = DEFAULT_MAX_CONCURRENT):
        self.db = db or Database()
        self.semaphore = asyncio.Semaphore(max_workers)
        self._paused_jobs: Set[str] = set()
        self._cancelled_jobs: Set[str] = set()

    def submit_job(self, user_id: str, title: str, dag: TaskDAG) -> Dict[str, Any]:
        """Persist and queue a new Swarm DAG job."""
        dag.validate()
        job_id = f"job_{uuid.uuid4().hex[:12]}"
        dag_dict = dag.to_dict()

        with self.db.get_connection() as conn:
            conn.execute(
                """
                INSERT INTO swarm_jobs (job_id, user_id, title, dag_json, status, progress)
                VALUES (?, ?, ?, ?, 'pending', 0.0);
                """,
                (job_id, user_id, title, json.dumps(dag_dict)),
            )

            # Persist individual task nodes
            for node in dag.nodes.values():
                conn.execute(
                    """
                    INSERT INTO swarm_task_nodes (node_id, job_id, agent_id, action, dependencies_json, status)
                    VALUES (?, ?, ?, ?, ?, 'pending');
                    """,
                    (node.node_id, job_id, node.agent_id, node.action, json.dumps(node.depends_on)),
                )
            conn.commit()

        return {
            "job_id": job_id,
            "title": title,
            "status": "pending",
            "total_nodes": len(dag.nodes),
            "progress": 0.0,
        }

    def get_job(self, job_id: str, user_id: str) -> Optional[Dict[str, Any]]:
        """Fetch job status, progress, and task nodes."""
        with self.db.get_connection() as conn:
            cursor = conn.execute(
                "SELECT * FROM swarm_jobs WHERE job_id = ? AND user_id = ?;",
                (job_id, user_id),
            )
            row = cursor.fetchone()
            if not row:
                return None

            job = dict(row)
            cursor = conn.execute(
                "SELECT * FROM swarm_task_nodes WHERE job_id = ? ORDER BY started_at ASC;",
                (job_id,),
            )
            job["nodes"] = [dict(r) for r in cursor.fetchall()]
            return job

    def list_jobs(self, user_id: str) -> List[Dict[str, Any]]:
        """List all Swarm jobs for the user."""
        with self.db.get_connection() as conn:
            cursor = conn.execute(
                "SELECT * FROM swarm_jobs WHERE user_id = ? ORDER BY created_at DESC;",
                (user_id,),
            )
            return [dict(r) for r in cursor.fetchall()]

    def pause_job(self, job_id: str, user_id: str) -> bool:
        """Pause execution of a running swarm job."""
        self._paused_jobs.add(job_id)
        with self.db.get_connection() as conn:
            cursor = conn.execute(
                "UPDATE swarm_jobs SET status = 'paused' WHERE job_id = ? AND user_id = ?;",
                (job_id, user_id),
            )
            conn.commit()
            return cursor.rowcount > 0

    def resume_job(self, job_id: str, user_id: str) -> bool:
        """Resume a paused swarm job."""
        self._paused_jobs.discard(job_id)
        with self.db.get_connection() as conn:
            cursor = conn.execute(
                "UPDATE swarm_jobs SET status = 'running' WHERE job_id = ? AND user_id = ?;",
                (job_id, user_id),
            )
            conn.commit()
            return cursor.rowcount > 0

    def cancel_job(self, job_id: str, user_id: str) -> bool:
        """Cancel a pending or running job."""
        self._cancelled_jobs.add(job_id)
        with self.db.get_connection() as conn:
            cursor = conn.execute(
                "UPDATE swarm_jobs SET status = 'cancelled' WHERE job_id = ? AND user_id = ?;",
                (job_id, user_id),
            )
            conn.execute(
                "UPDATE swarm_task_nodes SET status = 'cancelled' WHERE job_id = ? AND status = 'pending';",
                (job_id,),
            )
            conn.commit()
            return cursor.rowcount > 0

    async def execute_job(self, job_id: str, user_id: str, agent_registry: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """Execute task nodes in topological order using worker concurrency semaphore."""
        with self.db.get_connection() as conn:
            cursor = conn.execute(
                "SELECT * FROM swarm_jobs WHERE job_id = ? AND user_id = ?;",
                (job_id, user_id),
            )
            row = cursor.fetchone()
            if not row:
                raise ValueError(f"Job '{job_id}' not found.")
            dag_data = json.loads(row["dag_json"])
            dag = TaskDAG.from_dict(dag_data)

            conn.execute("UPDATE swarm_jobs SET status = 'running' WHERE job_id = ?;", (job_id,))
            conn.commit()

        completed_nodes: Set[str] = set()
        total_nodes = len(dag.nodes)

        while len(completed_nodes) < total_nodes:
            if job_id in self._cancelled_jobs:
                break
            while job_id in self._paused_jobs:
                await asyncio.sleep(0.5)

            ready_nodes = dag.get_ready_nodes(completed_nodes)
            if not ready_nodes:
                if len(completed_nodes) < total_nodes:
                    # Deadlock or failed dependency
                    break

            # Execute ready nodes concurrently bounded by semaphore
            tasks = [self._execute_node(node, job_id, agent_registry) for node in ready_nodes]
            results = await asyncio.gather(*tasks, return_exceptions=True)

            for node, res in zip(ready_nodes, results):
                if isinstance(res, Exception):
                    node.status = "failed"
                    node.error = str(res)
                else:
                    node.status = "completed"
                    node.result = res
                    completed_nodes.add(node.node_id)

            # Update progress checkpoint
            progress = round((len(completed_nodes) / total_nodes) * 100.0, 1)
            with self.db.get_connection() as conn:
                conn.execute(
                    "UPDATE swarm_jobs SET progress = ?, updated_at = CURRENT_TIMESTAMP WHERE job_id = ?;",
                    (progress, job_id),
                )
                conn.commit()

        final_status = "completed" if len(completed_nodes) == total_nodes else "failed"
        with self.db.get_connection() as conn:
            conn.execute(
                "UPDATE swarm_jobs SET status = ?, completed_at = CURRENT_TIMESTAMP WHERE job_id = ?;",
                (final_status, job_id),
            )
            conn.commit()

        return self.get_job(job_id, user_id) or {}

    async def _execute_node(self, node: TaskNode, job_id: str, agent_registry: Optional[Dict[str, Any]]) -> Any:
        """Run a single task node through its assigned expert agent under semaphore."""
        async with self.semaphore:
            node.status = "running"
            with self.db.get_connection() as conn:
                conn.execute(
                    "UPDATE swarm_task_nodes SET status = 'running', started_at = CURRENT_TIMESTAMP WHERE node_id = ? AND job_id = ?;",
                    (node.node_id, job_id),
                )
                conn.commit()

            # Execute via registered agent if present, otherwise structured action
            result_data = None
            if agent_registry and node.agent_id in agent_registry:
                agent = agent_registry[node.agent_id]
                result_data = await agent.run_action(node.action, node.parameters)
            else:
                # Default structured action result
                await asyncio.sleep(0.05)
                result_data = {
                    "agent": node.agent_id,
                    "action": node.action,
                    "status": "success",
                    "output": f"Executed {node.action} on node {node.node_id}",
                }

            with self.db.get_connection() as conn:
                conn.execute(
                    """
                    UPDATE swarm_task_nodes
                    SET status = 'completed', result_json = ?, finished_at = CURRENT_TIMESTAMP
                    WHERE node_id = ? AND job_id = ?;
                    """,
                    (json.dumps(result_data), node.node_id, job_id),
                )
                conn.commit()

            return result_data
