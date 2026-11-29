"""Integration tests for N.O.I.R. First-Party API Endpoints."""

import pytest
from pathlib import Path
from starlette.testclient import TestClient

from backend.db.database import Database
from backend.auth.manager import AuthManager
from backend.api.middleware import FirstPartyAuthMiddleware
from noir.core.config import NoirConfig
from noir.api.app import create_app


@pytest.fixture
def api_client(tmp_path: Path):
    test_db = tmp_path / "test_api.sqlite3"
    db = Database(db_path=test_db)
    auth_mgr = AuthManager(db=db)

    # Pre-seed owner and test keys
    owner = auth_mgr.get_owner()
    admin_key = auth_mgr.create_api_key(
        user_id=owner["user_id"],
        name="Admin Test Key",
        scopes=["admin"],
    )["api_key"]

    chat_only_key = auth_mgr.create_api_key(
        user_id=owner["user_id"],
        name="Chat Only Key",
        scopes=["chat"],
    )["api_key"]

    cfg = NoirConfig()
    cfg.api.enable_auth = True
    app = create_app(config=cfg)

    # Wire test auth manager into middleware
    for middleware in app.user_middleware:
        if middleware.cls == FirstPartyAuthMiddleware:
            middleware.kwargs["auth_manager"] = auth_mgr

    client = TestClient(app)
    return {
        "client": client,
        "admin_key": admin_key,
        "chat_only_key": chat_only_key,
    }


def test_health_endpoint_public(api_client):
    client = api_client["client"]
    res = client.get("/api/v1/health")
    assert res.status_code == 200
    data = res.json()
    assert data["status"] == "healthy"
    assert data["system"] == "N.O.I.R."


def test_auth_protection(api_client):
    client = api_client["client"]

    # 1. No Auth header -> 401
    res = client.get("/api/v1/system/info")
    assert res.status_code == 401

    # 2. Invalid Auth -> 401
    res = client.get("/api/v1/system/info", headers={"Authorization": "Bearer invalid_token"})
    assert res.status_code == 401

    # 3. Valid Auth -> 200
    res = client.get(
        "/api/v1/system/info",
        headers={"Authorization": f"Bearer {api_client['admin_key']}"},
    )
    assert res.status_code == 200
    assert res.json()["system"] == "N.O.I.R."


def test_chat_endpoint_with_scopes(api_client, monkeypatch):
    from noir.router.cognitive_router import CognitiveRouter
    from noir.models.base import GenerationResponse

    async def fake_route(self, prompt, **kwargs):
        return GenerationResponse(text="Instruction received and processed.", model="test-model")

    monkeypatch.setattr(CognitiveRouter, "route", fake_route)
    client = api_client["client"]

    # 1. Chat with valid chat scope
    res = client.post(
        "/api/v1/chat",
        headers={"Authorization": f"Bearer {api_client['chat_only_key']}"},
        json={"message": "Hello N.O.I.R."},
    )
    assert res.status_code == 200
    assert "instruction" in res.json()["response"].lower()

    # 2. Chat with admin key
    res = client.post(
        "/api/v1/chat",
        headers={"Authorization": f"Bearer {api_client['admin_key']}"},
        json={"message": "System status"},
    )
    assert res.status_code == 200


def test_models_endpoint(api_client):
    client = api_client["client"]
    res = client.get(
        "/api/v1/models",
        headers={"Authorization": f"Bearer {api_client['admin_key']}"},
    )
    assert res.status_code == 200
    data = res.json()
    assert len(data["models"]) >= 2
    assert data["models"][0]["id"] == "qwen2.5:1.5b"


def test_tasks_lifecycle(api_client):
    client = api_client["client"]
    headers = {"Authorization": f"Bearer {api_client['admin_key']}"}

    # Create task
    res = client.post(
        "/api/v1/tasks",
        headers=headers,
        json={"title": "HSC Physics Study Session", "priority": 1},
    )
    assert res.status_code == 200
    task_id = res.json()["task_id"]

    # List tasks
    res = client.get("/api/v1/tasks", headers=headers)
    assert res.status_code == 200
    tasks = res.json()["tasks"]
    assert any(t["task_id"] == task_id for t in tasks)

    # Update task
    res = client.patch(f"/api/v1/tasks/{task_id}", headers=headers, json={"status": "completed"})
    assert res.status_code == 200
    assert res.json()["status"] == "completed"


def test_sync_push_and_pull(api_client):
    client = api_client["client"]
    headers = {"Authorization": f"Bearer {api_client['admin_key']}"}

    # Push delta
    res = client.post(
        "/api/v1/sync/push",
        headers=headers,
        json={
            "device_id": "pixel_mobile_01",
            "entity_type": "task",
            "encrypted_delta": "ciphertext_sample_12345",
        },
    )
    assert res.status_code == 200
    assert res.json()["processed"] is True

    # Pull deltas
    res = client.get("/api/v1/sync/pull", headers=headers)
    assert res.status_code == 200
    deltas = res.json()["deltas"]
    assert len(deltas) >= 1
    assert deltas[-1]["encrypted_delta"] == "ciphertext_sample_12345"
