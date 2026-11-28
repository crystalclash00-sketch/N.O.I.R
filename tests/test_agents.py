"""Integration tests for N.O.I.R. Master-of-Experts Agents and Swarm API."""

import pytest
from pathlib import Path
from starlette.testclient import TestClient

from backend.db.database import Database
from backend.auth.manager import AuthManager
from backend.api.middleware import FirstPartyAuthMiddleware
from noir.core.config import NoirConfig
from noir.api.app import create_app
from noir.agents import get_default_agent_registry
from noir.agents.planner import PlannerAgent


def test_agent_registry():
    registry = get_default_agent_registry()
    agents = registry.list_agents()
    assert len(agents) == 6

    agent_ids = {a["agent_id"] for a in agents}
    assert "orchestrator" in agent_ids
    assert "planner" in agent_ids
    assert "researcher" in agent_ids
    assert "coder" in agent_ids
    assert "architect" in agent_ids
    assert "qa" in agent_ids


def test_planner_agent_dag_generation():
    planner = PlannerAgent()
    dag = planner.create_standard_plan("Build HSC physics calculator")
    assert dag.validate() is True
    assert len(dag.nodes) == 4
    assert "task_1_research" in dag.nodes
    assert "task_4_qa" in dag.nodes


@pytest.fixture
def swarm_api_client(tmp_path: Path):
    test_db = tmp_path / "test_swarm_api.sqlite3"
    db = Database(db_path=test_db)
    auth_mgr = AuthManager(db=db)

    owner = auth_mgr.get_owner()
    admin_key = auth_mgr.create_api_key(
        user_id=owner["user_id"],
        name="Swarm Admin Key",
        scopes=["admin"],
    )["api_key"]

    cfg = NoirConfig()
    cfg.api.enable_auth = True
    app = create_app(config=cfg)
    app.state.db = db

    for middleware in app.user_middleware:
        if middleware.cls == FirstPartyAuthMiddleware:
            middleware.kwargs["auth_manager"] = auth_mgr

    client = TestClient(app)
    return {
        "client": client,
        "admin_key": admin_key,
        "db": db,
    }


def test_agents_and_swarm_api(swarm_api_client):
    client = swarm_api_client["client"]
    headers = {"Authorization": f"Bearer {swarm_api_client['admin_key']}"}

    # 1. List Agents via API
    res = client.get("/api/v1/agents", headers=headers)
    assert res.status_code == 200
    assert res.json()["count"] == 6

    # 2. Submit Swarm DAG Job via API
    res = client.post(
        "/api/v1/swarm/jobs",
        headers=headers,
        json={
            "title": "HSC Revision Automated Pipeline",
            "nodes": [
                {
                    "node_id": "step_1",
                    "agent_id": "researcher",
                    "action": "extract_notes",
                    "parameters": {"subject": "Physics"},
                },
                {
                    "node_id": "step_2",
                    "agent_id": "qa",
                    "action": "verify_formulas",
                    "depends_on": ["step_1"],
                },
            ],
        },
    )
    assert res.status_code == 200
    job_id = res.json()["job"]["job_id"]

    # 3. Get Swarm Job Status
    res = client.get(f"/api/v1/swarm/jobs/{job_id}", headers=headers)
    assert res.status_code == 200
    assert res.json()["job"]["job_id"] == job_id

    # 4. Pause Swarm Job
    res = client.post(f"/api/v1/swarm/jobs/{job_id}/pause", headers=headers)
    assert res.status_code == 200

    # 5. Resume Swarm Job
    res = client.post(f"/api/v1/swarm/jobs/{job_id}/resume", headers=headers)
    assert res.status_code == 200

    # 6. Cancel Swarm Job
    res = client.delete(f"/api/v1/swarm/jobs/{job_id}", headers=headers)
    assert res.status_code == 200
    assert res.json()["message"] == "Job cancelled."
