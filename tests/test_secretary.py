"""Unit and Integration Tests for N.O.I.R. Personal Secretary."""

import pytest
from starlette.testclient import TestClient

from backend.db.database import Database
from backend.auth.manager import AuthManager
from backend.auth.security import generate_secure_api_key
from noir.api.app import create_app
from noir.secretary.manager import SecretaryManager


@pytest.fixture
def temp_db(tmp_path):
    db_file = tmp_path / "test_sec.sqlite3"
    db = Database(db_path=db_file)
    db.initialize()
    return db


def test_secretary_manager_lifecycle(temp_db):
    mgr = SecretaryManager(db=temp_db)
    user_id = "usr_sec_test_01"

    # 1. Add routines
    r1 = mgr.add_routine(user_id=user_id, title="Morning Physics Problem Solving", time_of_day="06:30")
    r2 = mgr.add_routine(user_id=user_id, title="Evening Calculus Practice", time_of_day="19:00")
    assert r1["title"] == "Morning Physics Problem Solving"

    routines = mgr.list_routines(user_id)
    assert len(routines) == 2
    assert routines[0]["time_of_day"] == "06:30"

    # 2. Add reminders
    rem1 = mgr.add_reminder(user_id=user_id, message="Submit Chemistry Lab Report", due_at="2026-11-29 14:00", priority="high")
    rem2 = mgr.add_reminder(user_id=user_id, message="Revise Genetics Monohybrid Ratios", due_at="2026-11-30 18:00")
    assert rem1["priority"] == "high"

    active_reminders = mgr.list_reminders(user_id, include_completed=False)
    assert len(active_reminders) == 2

    # 3. Complete a reminder
    success = mgr.complete_reminder(rem1["reminder_id"], user_id)
    assert success is True

    active_after = mgr.list_reminders(user_id, include_completed=False)
    assert len(active_after) == 1
    assert active_after[0]["reminder_id"] == rem2["reminder_id"]

    all_reminders = mgr.list_reminders(user_id, include_completed=True)
    assert len(all_reminders) == 2

    # 4. Daily agenda
    agenda = mgr.get_daily_agenda(user_id)
    assert agenda["user_id"] == user_id
    assert len(agenda["routines"]) == 2
    assert len(agenda["reminders"]) == 1
    assert "scheduled daily routines" in agenda["briefing"]


def test_secretary_api_endpoints(temp_db):
    auth_mgr = AuthManager(db=temp_db)
    owner = auth_mgr.get_owner()
    raw_key = auth_mgr.create_api_key(
        user_id=owner["user_id"],
        name="Secretary Key",
        scopes=["secretary:read", "secretary:write"],
    )["api_key"]

    app = create_app(db=temp_db)
    client = TestClient(app)
    headers = {"Authorization": f"Bearer {raw_key}"}

    # 1. Create routine via API
    res_rtn = client.post(
        "/api/v1/secretary/routines",
        json={"title": "Morning Routine", "time_of_day": "07:00", "recurrence": "daily"},
        headers=headers,
    )
    assert res_rtn.status_code == 201
    assert res_rtn.json()["title"] == "Morning Routine"

    # 2. List routines via API
    res_list_rtn = client.get("/api/v1/secretary/routines", headers=headers)
    assert res_list_rtn.status_code == 200
    assert res_list_rtn.json()["total"] == 1

    # 3. Create reminder via API
    res_rem = client.post(
        "/api/v1/secretary/reminders",
        json={"message": "Solve 5 Thermodynamics Problems", "due_at": "2026-11-28 21:00", "priority": "high"},
        headers=headers,
    )
    assert res_rem.status_code == 201
    rem_id = res_rem.json()["reminder_id"]

    # 4. Get Agenda via API
    res_agenda = client.get("/api/v1/secretary/agenda", headers=headers)
    assert res_agenda.status_code == 200
    assert res_agenda.json()["total_items"] == 2

    # 5. Complete reminder via API
    res_comp = client.post(f"/api/v1/secretary/reminders/{rem_id}/complete", headers=headers)
    assert res_comp.status_code == 200
    assert res_comp.json()["status"] == "completed"

    # 6. Verify agenda shows 0 active reminders
    res_agenda2 = client.get("/api/v1/secretary/agenda", headers=headers)
    assert len(res_agenda2.json()["reminders"]) == 0
