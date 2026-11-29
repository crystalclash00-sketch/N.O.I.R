"""Unit and Integration tests for N.O.I.R. Persistent Unified Memory."""

import pytest
from pathlib import Path
from starlette.testclient import TestClient

from backend.db.database import Database
from backend.auth.manager import AuthManager
from backend.api.middleware import FirstPartyAuthMiddleware
from noir.core.config import NoirConfig
from noir.api.app import create_app
from noir.memory.store import MemoryStore
from noir.memory.embeddings import compute_deterministic_embedding, cosine_similarity
from noir.memory.context_assembler import ContextAssembler


def test_embedding_and_cosine_similarity():
    v1 = compute_deterministic_embedding("quantum mechanics physics")
    v2 = compute_deterministic_embedding("quantum physics principles")
    v3 = compute_deterministic_embedding("baking chocolate cake recipe")

    assert len(v1) == 384
    sim_related = cosine_similarity(v1, v2)
    sim_unrelated = cosine_similarity(v1, v3)

    assert sim_related > sim_unrelated
    assert sim_related > 0.3


def test_memory_store_crud(tmp_path: Path):
    db_file = tmp_path / "test_memory.sqlite3"
    db = Database(db_path=db_file)
    store = MemoryStore(db=db)
    user_id = "usr_test_01"

    # 1. Add Fact
    fact = store.add_fact(
        user_id=user_id,
        content="Prefers dark obsidian aesthetic with cyan accents",
        category="preference",
    )
    fact_id = fact["fact_id"]
    assert fact_id.startswith("fact_")
    assert fact["content"] == "Prefers dark obsidian aesthetic with cyan accents"

    # 2. Get Fact
    fetched = store.get_fact(fact_id, user_id)
    assert fetched is not None
    assert fetched["content"] == fact["content"]

    # 3. Duplicate Handling
    dup = store.add_fact(
        user_id=user_id,
        content="Prefers dark obsidian aesthetic with cyan accents",
        category="preference",
    )
    assert dup["fact_id"] == fact_id

    # 4. Search Fact
    results = store.search_facts("obsidian aesthetic theme", user_id=user_id)
    assert len(results) >= 1
    assert results[0]["fact_id"] == fact_id

    # 5. Update Fact
    updated = store.update_fact(fact_id, user_id, "Prefers pure obsidian black")
    assert updated is True
    assert store.get_fact(fact_id, user_id)["content"] == "Prefers pure obsidian black"

    # 6. Delete Fact
    deleted = store.delete_fact(fact_id, user_id)
    assert deleted is True
    assert store.get_fact(fact_id, user_id) is None


def test_context_assembler(tmp_path: Path):
    db_file = tmp_path / "test_context.sqlite3"
    db = Database(db_path=db_file)
    store = MemoryStore(db=db)
    user_id = "usr_student_01"

    store.add_fact(
        user_id=user_id,
        content="Studying Bangladesh HSC Physics Chapter 4 Newtonian Mechanics",
        category="study",
    )
    store.add_fact(
        user_id=user_id,
        content="Allergic to penicillin",
        category="medical",
    )

    assembler = ContextAssembler(store=store)
    context = assembler.assemble("Physics exam revision", user_id=user_id)

    assert "<user_memory>" in context
    assert "Newtonian Mechanics" in context
    assert "</user_memory>" in context


@pytest.fixture
def memory_api_client(tmp_path: Path):
    test_db = tmp_path / "test_mem_api.sqlite3"
    db = Database(db_path=test_db)
    auth_mgr = AuthManager(db=db)

    owner = auth_mgr.get_owner()
    admin_key = auth_mgr.create_api_key(
        user_id=owner["user_id"],
        name="Memory Test Key",
        scopes=["admin"],
    )["api_key"]

    cfg = NoirConfig()
    cfg.api.enable_auth = True
    app = create_app(config=cfg)
    app.state.db = db  # Attach test database to app state

    for middleware in app.user_middleware:
        if middleware.cls == FirstPartyAuthMiddleware:
            middleware.kwargs["auth_manager"] = auth_mgr

    client = TestClient(app)
    return {
        "client": client,
        "admin_key": admin_key,
        "db": db,
    }


def test_memory_api_endpoints(memory_api_client, monkeypatch):
    from noir.router.cognitive_router import CognitiveRouter
    from noir.models.base import GenerationResponse

    async def fake_route(self, prompt, **kwargs):
        return GenerationResponse(text="Your morning routine is at 6:30 AM.", model="test-model")

    monkeypatch.setattr(CognitiveRouter, "route", fake_route)
    client = memory_api_client["client"]
    headers = {"Authorization": f"Bearer {memory_api_client['admin_key']}"}

    # 1. Add Fact via API
    res = client.post(
        "/api/v1/memory/facts",
        headers=headers,
        json={
            "content": "Wake-up routine starts at 6:30 AM every morning",
            "category": "routine",
        },
    )
    assert res.status_code == 200
    fact_id = res.json()["fact"]["fact_id"]

    # 2. List Facts via API
    res = client.get("/api/v1/memory/facts", headers=headers)
    assert res.status_code == 200
    assert any(f["fact_id"] == fact_id for f in res.json()["facts"])

    # 3. Semantic Search via API
    res = client.post(
        "/api/v1/memory/search",
        headers=headers,
        json={"query": "morning wake-up time", "top_k": 3},
    )
    assert res.status_code == 200
    matches = res.json()["matches"]
    assert len(matches) >= 1
    assert matches[0]["fact_id"] == fact_id

    # 4. Chat with Memory Grounding
    res = client.post(
        "/api/v1/chat",
        headers=headers,
        json={"message": "What time is my morning routine?", "enable_memory": True},
    )
    assert res.status_code == 200
    assert res.json()["memory_grounded"] is True

    # 5. Delete Fact via API
    res = client.delete(f"/api/v1/memory/facts/{fact_id}", headers=headers)
    assert res.status_code == 200
    assert res.json()["fact_id"] == fact_id
