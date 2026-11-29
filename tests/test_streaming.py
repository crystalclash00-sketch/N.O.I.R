"""Integration tests for the local SSE chat contract."""
from pathlib import Path

from starlette.testclient import TestClient

from backend.db.database import Database
from backend.auth.manager import AuthManager
from backend.api.middleware import FirstPartyAuthMiddleware
from noir.core.config import NoirConfig
from noir.api.app import create_app
from noir.router.cognitive_router import CognitiveRouter


def _client(tmp_path: Path):
    db = Database(db_path=tmp_path / "stream.sqlite3")
    auth = AuthManager(db=db)
    owner = auth.get_owner()
    key = auth.create_api_key(
        user_id=owner["user_id"], name="Streaming Test", scopes=["chat"]
    )["api_key"]
    config = NoirConfig()
    config.api.enable_auth = True
    app = create_app(config=config)
    app.state.db = db
    for middleware in app.user_middleware:
        if middleware.cls == FirstPartyAuthMiddleware:
            middleware.kwargs["auth_manager"] = auth
    return TestClient(app), {"Authorization": f"Bearer {key}"}


def test_local_chat_stream_emits_real_token_events(tmp_path: Path, monkeypatch):
    async def fake_stream(self, prompt):
        assert "Explain streaming" in prompt
        assert "Study Tutor" in prompt
        yield "Hello"
        yield " "
        yield "world"

    monkeypatch.setattr(CognitiveRouter, "stream_local", fake_stream)
    client, headers = _client(tmp_path)
    response = client.post(
        "/api/v1/chat",
        headers=headers,
        json={"message": "Explain streaming", "stream": True, "enable_memory": False, "skill_id": "study_tutor"},
    )
    assert response.status_code == 200
    assert response.headers["content-type"].startswith("text/event-stream")
    assert '"event": "start"' in response.text
    assert '"chunk": "Hello"' in response.text
    assert '"chunk": " "' in response.text
    assert '"chunk": "world"' in response.text
    assert '"event": "done"' in response.text


def test_streaming_rejects_non_local_routes(tmp_path: Path):
    client, headers = _client(tmp_path)
    response = client.post(
        "/api/v1/chat",
        headers=headers,
        json={"message": "Use external provider", "stream": True, "force_tier": 2},
    )
    assert response.status_code == 400
    assert "local model route only" in response.json()["detail"]
