"""Tests for N.O.I.R.'s safe, read-only skill catalogue."""
from pathlib import Path

from starlette.testclient import TestClient

from backend.db.database import Database
from backend.auth.manager import AuthManager
from backend.api.middleware import FirstPartyAuthMiddleware
from noir.core.config import NoirConfig
from noir.api.app import create_app
from noir.skills.registry import SkillRegistry


def test_skill_registry_is_curated_and_has_no_permission_effects():
    registry = SkillRegistry()
    skills = registry.list_skills()
    assert len(skills) >= 8
    assert {item["skill_id"] for item in skills} >= {
        "research", "software_engineering", "architecture", "planning",
        "writing", "data_analysis", "study_tutor", "creative_brief",
    }
    assert all(item["permission_effect"] == "none" for item in skills)
    assert registry.get("software_engineering") is not None
    assert registry.get("../secrets") is None


def test_skill_catalogue_api(tmp_path: Path):
    db = Database(db_path=tmp_path / "skills.sqlite3")
    auth_mgr = AuthManager(db=db)
    owner = auth_mgr.get_owner()
    key = auth_mgr.create_api_key(
        user_id=owner["user_id"], name="Skills Read Key", scopes=["chat"]
    )["api_key"]

    cfg = NoirConfig()
    cfg.api.enable_auth = True
    app = create_app(config=cfg)
    app.state.db = db
    for middleware in app.user_middleware:
        if middleware.cls == FirstPartyAuthMiddleware:
            middleware.kwargs["auth_manager"] = auth_mgr

    client = TestClient(app)
    headers = {"Authorization": f"Bearer {key}"}
    listed = client.get("/api/v1/skills", headers=headers)
    assert listed.status_code == 200
    assert listed.json()["count"] >= 8

    detail = client.get("/api/v1/skills/software_engineering", headers=headers)
    assert detail.status_code == 200
    assert "Run relevant checks" in detail.json()["skill"]["instructions"]
    assert detail.json()["skill"]["permission_effect"] == "none"

    missing = client.get("/api/v1/skills/not-a-skill", headers=headers)
    assert missing.status_code == 404
