"""End-to-End System Integration Automated Test Suite for N.O.I.R."""

from pathlib import Path
from starlette.testclient import TestClient

from backend.db.database import Database
from backend.auth.manager import AuthManager
from noir.api.app import create_app
from noir.core.compliance import ZeroPaidAuditor
from noir.voice.identity import OBSIDIAN_VOICE
from backend.api.v1 import routes_voice
from noir.voice.audio_fx import create_wav_header
from noir.router.cognitive_router import CognitiveRouter
from noir.models.base import GenerationResponse


def test_complete_e2e_lifecycle(tmp_path: Path, monkeypatch):
    """Verify all 10 core subsystems interact seamlessly in an unbroken workflow."""
    test_db_path = tmp_path / "e2e_integration.sqlite3"
    db = Database(db_path=test_db_path)
    db.initialize()

    # Keep the end-to-end suite deterministic and offline: neural model behavior is
    # covered by the dedicated adapter tests, while this verifies API routing/audio.
    class FakeVoiceEngine:
        def synthesize(self, text: str) -> bytes:
            return create_wav_header(b"\x00\x00" * 600, sample_rate=24000)

    monkeypatch.setattr(routes_voice, "get_voice_engine", lambda voice="am_onyx", speed=0.94: FakeVoiceEngine())

    async def fake_route(self, prompt, **kwargs):
        return GenerationResponse(text="E2E inference response.", model="test-model")

    monkeypatch.setattr(CognitiveRouter, "route", fake_route)
    app = create_app(db=db)
    client = TestClient(app)

    # 1. Gateway Health
    res_health = client.get("/api/v1/health")
    assert res_health.status_code == 200
    assert res_health.json()["system"] == "N.O.I.R."

    # 2. Authentication & Scoped Key Issuance
    auth_mgr = AuthManager(db=db)
    owner = auth_mgr.get_owner()
    key_record = auth_mgr.create_api_key(
        user_id=owner["user_id"],
        name="Automated E2E Key",
        scopes=["admin"],
    )
    headers = {"Authorization": f"Bearer {key_record['api_key']}"}

    # 3. Persistent Memory Grounding
    res_mem = client.post(
        "/api/v1/memory/facts",
        json={"content": "Candidate preparing for HSC Physics and Higher Mathematics", "category": "study"},
        headers=headers,
    )
    assert res_mem.status_code == 200

    # 4. Cognitive Chat Routing
    res_chat = client.post(
        "/api/v1/chat",
        json={"prompt": "Summarize my syllabus preparation plan"},
        headers=headers,
    )
    assert res_chat.status_code == 200
    assert "response" in res_chat.json()

    # 5. Master-of-Experts Swarm DAG
    res_swarm = client.post(
        "/api/v1/swarm/jobs",
        json={"objective": "Solve Newtonian Mechanics and Differentiation exercises"},
        headers=headers,
    )
    assert res_swarm.status_code in (200, 201)
    assert res_swarm.json()["total_nodes"] == 4

    # 6. Personal Secretary Scheduling & Daily Agenda
    client.post(
        "/api/v1/secretary/routines",
        json={"title": "Morning Mechanics Problem Set", "time_of_day": "06:30", "recurrence": "daily"},
        headers=headers,
    )
    client.post(
        "/api/v1/secretary/reminders",
        json={"message": "Revise Integration by Parts", "due_at": "2026-11-28 20:00", "priority": "high"},
        headers=headers,
    )
    res_agenda = client.get("/api/v1/secretary/agenda", headers=headers)
    assert res_agenda.status_code == 200
    assert len(res_agenda.json()["routines"]) == 1
    assert len(res_agenda.json()["reminders"]) == 1

    # 7. HSC Science Study Management (Formulas & Drills)
    res_form = client.get("/api/v1/study/hsc/formulas?subject=Physics&q=Second", headers=headers)
    assert res_form.status_code == 200
    assert len(res_form.json()["formulas"]) >= 1

    res_drill = client.post("/api/v1/study/hsc/drill/generate?subject=Physics", headers=headers)
    assert res_drill.status_code == 200

    res_eval = client.post(
        "/api/v1/study/hsc/drill/evaluate",
        json={"answers": {"q_phy_01": 0}, "duration_minutes": 10},
        headers=headers,
    )
    assert res_eval.status_code == 200
    assert res_eval.json()["correct_answers"] == 1

    # 8. Autonomous System Tools & OS Sandbox Guardrails
    res_tool = client.post(
        "/api/v1/tools/execute",
        json={"tool_name": "system_info", "parameters": {}},
        headers=headers,
    )
    assert res_tool.status_code == 200
    assert res_tool.json()["success"] is True

    res_bad = client.post(
        "/api/v1/tools/execute",
        json={"tool_name": "cmd_exec", "parameters": {"command": "del /s /q C:\\"}},
        headers=headers,
    )
    assert res_bad.json()["success"] is False

    # 9. Original Neural Obsidian Voice Synthesis
    res_voice = client.post(
        "/api/v1/voice/synthesize",
        json={"text": "All N.O.I.R. subsystems operating within baseline parameters.", "engine": "local"},
        headers=headers,
    )
    assert res_voice.status_code == 200
    assert res_voice.headers["content-type"] == "audio/wav"
    assert res_voice.headers["x-voice-identity"] == OBSIDIAN_VOICE.identity_name
    assert len(res_voice.content) > 1000

    # 10. Zero-Paid Compliance Static Audit
    auditor = ZeroPaidAuditor(repo_root=Path(__file__).parent.parent)
    result = auditor.audit()
    assert result["compliant"] is True
    assert result["violations_count"] == 0
