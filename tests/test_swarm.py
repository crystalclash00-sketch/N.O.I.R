"""Unit tests for N.O.I.R. Asynchronous Swarm DAG & Scheduler."""

import pytest
from pathlib import Path

from backend.db.database import Database
from noir.swarm.dag import TaskDAG, TaskNode
from noir.swarm.scheduler import SwarmScheduler


def test_dag_cycle_detection():
    dag = TaskDAG()
    dag.add_node("n1", "researcher", "action1", depends_on=["n2"])
    dag.add_node("n2", "coder", "action2", depends_on=["n1"])

    with pytest.raises(ValueError, match="Cycle detected"):
        dag.validate()


def test_dag_ready_nodes_topological():
    dag = TaskDAG()
    dag.add_node("step1", "researcher", "gather")
    dag.add_node("step2", "coder", "implement", depends_on=["step1"])
    dag.add_node("step3", "qa", "verify", depends_on=["step2"])

    assert dag.validate() is True

    # Initial ready node should be step1
    ready = dag.get_ready_nodes(set())
    assert len(ready) == 1
    assert ready[0].node_id == "step1"

    # When step1 completes, step2 is ready
    ready2 = dag.get_ready_nodes({"step1"})
    assert len(ready2) == 1
    assert ready2[0].node_id == "step2"


@pytest.mark.asyncio
async def test_swarm_scheduler_execution(tmp_path: Path):
    db_file = tmp_path / "test_swarm.sqlite3"
    db = Database(db_path=db_file)
    scheduler = SwarmScheduler(db=db, max_workers=2)
    user_id = "usr_owner_001"

    dag = TaskDAG()
    dag.add_node("task_a", "researcher", "find_facts")
    dag.add_node("task_b", "coder", "write_code", depends_on=["task_a"])

    # Submit
    job_info = scheduler.submit_job(user_id=user_id, title="Test Swarm Job", dag=dag)
    job_id = job_info["job_id"]
    assert job_id.startswith("job_")
    assert job_info["status"] == "pending"

    # Execute
    completed_job = await scheduler.execute_job(job_id=job_id, user_id=user_id)
    assert completed_job["status"] == "completed"
    assert completed_job["progress"] == 100.0
    assert len(completed_job["nodes"]) == 2
    assert completed_job["nodes"][0]["status"] == "completed"
    assert completed_job["nodes"][1]["status"] == "completed"

    # List
    jobs = scheduler.list_jobs(user_id=user_id)
    assert len(jobs) == 1
