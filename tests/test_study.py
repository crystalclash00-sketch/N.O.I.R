"""Unit and Integration Tests for N.O.I.R. HSC Science Study Management."""

import pytest
from starlette.testclient import TestClient

from backend.db.database import Database
from backend.auth.manager import AuthManager
from noir.api.app import create_app
from noir.study.formula_vault import HSCFormulaVault
from noir.study.syllabus import HSCSyllabusTracker
from noir.study.drill import HSCExamDrill


@pytest.fixture
def temp_db(tmp_path):
    db_file = tmp_path / "test_study.sqlite3"
    db = Database(db_path=db_file)
    db.initialize()
    return db


def test_hsc_formula_vault_seeding_and_search(temp_db):
    vault = HSCFormulaVault(db=temp_db)

    # 1. Verify default seed entries exist
    all_formulas = vault.search()
    assert len(all_formulas) >= 15

    # 2. Search by subject
    physics_formulas = vault.search(subject="Physics")
    assert len(physics_formulas) >= 6
    for f in physics_formulas:
        assert f["subject"] == "Physics"

    # 3. Search by keyword
    dot_matches = vault.search(query="dot")
    assert len(dot_matches) >= 1
    assert "Dot" in dot_matches[0]["title"]
    assert r"\vec{A} \cdot \vec{B}" in dot_matches[0]["latex_expression"]

    # 4. Search Chemistry and Math
    chem_matches = vault.search(subject="Chemistry", query="Rydberg")
    assert len(chem_matches) >= 1
    assert "Hydrogen Spectrum" in chem_matches[0]["title"]

    math_matches = vault.search(subject="Higher Mathematics", query="Matrices")
    assert len(math_matches) >= 1

    # 5. Get formula by ID
    single = vault.get_formula("phy_mech_01")
    assert single is not None
    assert single["title"] == "Newton's Second Law & Momentum"


def test_hsc_syllabus_and_spaced_repetition(temp_db):
    tracker = HSCSyllabusTracker(db=temp_db)

    # 1. Retrieve topics
    topics = tracker.get_topics(subject="Physics", paper=1)
    assert len(topics) >= 4

    # 2. Get high priority revision queue
    queue = tracker.get_spaced_repetition_queue(limit=3)
    assert len(queue) == 3
    # Queue should be sorted ascending by mastery score (weakest first)
    assert queue[0]["mastery_score"] <= queue[1]["mastery_score"] <= queue[2]["mastery_score"]

    # 3. Update mastery score
    target_id = queue[0]["topic_id"]
    updated = tracker.update_mastery(target_id, 0.95)
    assert updated is True

    # Check updated topic
    all_top = tracker.get_topics()
    target_top = [t for t in all_top if t["topic_id"] == target_id][0]
    assert target_top["mastery_score"] == 0.95

    # 4. Progress overview
    overview = tracker.get_progress_overview()
    assert "Physics" in overview
    assert "Higher Mathematics" in overview
    assert overview["Physics"]["total_topics"] >= 7


def test_hsc_drill_evaluation_and_session_logging(temp_db):
    drill = HSCExamDrill(db=temp_db)
    user_id = "usr_student_01"

    # 1. Generate quiz
    quiz = drill.generate_quiz(subject="Physics", num_questions=2)
    assert quiz["total_questions"] == 2
    assert len(quiz["questions"]) == 2

    q1 = quiz["questions"][0]
    assert "question_id" in q1
    assert "options" in q1
    assert "correct_option_index" not in q1  # Stripped for client

    # 2. Evaluate quiz
    answers = {
        "q_phy_01": 0,  # Correct answer (0)
        "q_phy_02": 0,  # Correct answer (0)
    }
    result = drill.evaluate_quiz(user_id=user_id, answers=answers, duration_minutes=10)
    assert result["score_fraction"] == 1.0
    assert result["correct_answers"] == 2
    assert result["session_id"].startswith("ses_")

    # Verify session logged in database
    with temp_db.connection() as conn:
        sessions = conn.execute("SELECT * FROM hsc_study_sessions WHERE user_id = ?;", (user_id,)).fetchall()
        assert len(sessions) == 1
        assert sessions[0]["score"] == 1.0


def test_hsc_study_api_endpoints(temp_db):
    auth_mgr = AuthManager(db=temp_db)
    owner = auth_mgr.get_owner()
    raw_key = auth_mgr.create_api_key(
        user_id=owner["user_id"],
        name="Study Key",
        scopes=["study:read", "study:write"],
    )["api_key"]

    app = create_app(db=temp_db)
    client = TestClient(app)
    headers = {"Authorization": f"Bearer {raw_key}"}

    # 1. Search formulas via API
    res_f = client.get("/api/v1/study/hsc/formulas?subject=Physics", headers=headers)
    assert res_f.status_code == 200
    assert res_f.json()["total"] >= 6

    # 2. Get specific formula
    res_f1 = client.get("/api/v1/study/hsc/formulas/phy_vec_01", headers=headers)
    assert res_f1.status_code == 200
    assert "Dot" in res_f1.json()["title"]

    # 3. Get syllabus
    res_syl = client.get("/api/v1/study/hsc/syllabus?subject=Higher%20Mathematics", headers=headers)
    assert res_syl.status_code == 200
    assert res_syl.json()["total"] >= 5

    # 4. Get revision queue
    res_rev = client.get("/api/v1/study/hsc/revision-queue?limit=4", headers=headers)
    assert res_rev.status_code == 200
    assert res_rev.json()["total"] == 4

    # 5. Get progress
    res_prog = client.get("/api/v1/study/hsc/progress", headers=headers)
    assert res_prog.status_code == 200
    assert "Chemistry" in res_prog.json()["progress"]

    # 6. Generate drill
    res_drill = client.post("/api/v1/study/hsc/drill/generate?subject=Chemistry", headers=headers)
    assert res_drill.status_code == 200
    assert res_drill.json()["total_questions"] >= 1

    # 7. Evaluate drill
    res_eval = client.post(
        "/api/v1/study/hsc/drill/evaluate",
        json={"answers": {"q_chem_01": 0}, "duration_minutes": 12},
        headers=headers,
    )
    assert res_eval.status_code == 200
    assert res_eval.json()["correct_answers"] == 1
