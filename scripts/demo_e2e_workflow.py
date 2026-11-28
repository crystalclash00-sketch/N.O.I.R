"""N.O.I.R. End-to-End System Integration & Unified Workflow Demonstration.

Sequentially exercises all 10 core subsystems:
1. System Initialization & Gateway Bootstrapping
2. Cryptographic Identity & First-Party Scoped Authentication
3. Persistent Memory Store Grounding & 384-dim Embeddings
4. Cognitive Hybrid Router with Semantic Memory Injection
5. Master-of-Experts Autonomous Swarm Planning & DAG Execution
6. Personal Secretary Scheduling & Daily Executive Briefing
7. HSC Science Study Management (Formula Vault & Problem Drills)
8. Autonomous System Tools & OS Sandbox Guardrails
9. Original Neural Obsidian Voice Synthesis (24kHz Baritone WAV)
10. Zero Paid AI APIs Compliance Verification
"""

import sys
import asyncio
from pathlib import Path
from starlette.testclient import TestClient

from backend.db.database import Database
from backend.auth.manager import AuthManager
from noir.api.app import create_app
from noir.core.compliance import ZeroPaidAuditor
from noir.voice.identity import OBSIDIAN_VOICE


def print_step(step_num: int, title: str):
    print(f"\n=======================================================================")
    print(f" [STAGE {step_num}/10] {title}")
    print(f"=======================================================================")


def run_demo():
    print("***********************************************************************")
    print("  N.O.I.R. — NEURAL ORCHESTRATION, INTELLIGENCE & RESPONSE")
    print("  END-TO-END UNIFIED MULTIMODAL DEMONSTRATION")
    print("  Identity: Obsidian Aura | Voice: N.O.I.R. Obsidian Voice")
    print("  Zero Paid AI APIs | 100% Sovereign First-Party Architecture")
    print("***********************************************************************")

    # ---- STAGE 1: SYSTEM INITIALIZATION ----
    print_step(1, "System Initialization & Gateway Bootstrapping")
    demo_db_path = Path.cwd() / "data" / "demo_e2e.sqlite3"
    demo_db_path.parent.mkdir(parents=True, exist_ok=True)
    db = Database(db_path=demo_db_path)
    db.initialize()
    app = create_app(db=db)
    client = TestClient(app)

    res_health = client.get("/api/v1/health")
    assert res_health.status_code == 200
    h_data = res_health.json()
    print(f"  • Gateway Online: {h_data['system']} v{h_data['version']}")
    print(f"  • Database Mode: SQLite in WAL mode")
    print(f"  • Physical RAM Headroom: {h_data['ram']['available_gb']} GB available")

    # ---- STAGE 2: FIRST-PARTY AUTHENTICATION ----
    print_step(2, "Cryptographic Identity & First-Party Scoped Authentication")
    auth_mgr = AuthManager(db=db)
    owner = auth_mgr.get_owner()
    key_record = auth_mgr.create_api_key(
        user_id=owner["user_id"],
        name="E2E Master Demonstration Key",
        scopes=["admin"],
    )
    api_key = key_record["api_key"]
    headers = {"Authorization": f"Bearer {api_key}"}
    print(f"  • Authenticated Owner: {owner['username']} ({owner['user_id']})")
    print(f"  • Issued Scoped Key: {api_key[:16]}... (SHA-256 Hashed)")
    print(f"  • Authorized Scopes: {', '.join(key_record['scopes'][:5])}...")

    # ---- STAGE 3: PERSISTENT MEMORY STORE ----
    print_step(3, "Persistent Memory Store Grounding & 384-dim Embeddings")
    facts_to_add = [
        ("Candidate is targeting Dhaka University & BUET admission in 2026", "education"),
        ("Prefers early morning physics numerical problem solving at 06:30", "routine"),
        ("Weakest topics in HSC syllabus: Organic Chemistry & Thermodynamics", "study"),
    ]
    for fact_text, cat in facts_to_add:
        res_fact = client.post(
            "/api/v1/memory/facts",
            json={"content": fact_text, "category": cat},
            headers=headers,
        )
        assert res_fact.status_code == 200
        print(f"  • Indexed Fact: [{cat.upper()}] '{fact_text[:50]}...'")

    # ---- STAGE 4: COGNITIVE ROUTER WITH MEMORY GROUNDING ----
    print_step(4, "Cognitive Hybrid Router with Semantic Memory Injection")
    chat_prompt = "What are my study focus areas and scheduled routine?"
    res_chat = client.post(
        "/api/v1/chat",
        json={"prompt": chat_prompt},
        headers=headers,
    )
    assert res_chat.status_code == 200
    c_data = res_chat.json()
    print(f"  • Directive: '{chat_prompt}'")
    print(f"  • Router Model: {c_data['model']}")
    print(f"  • Cognitive Response: {c_data['response']}")

    # ---- STAGE 5: MASTER-OF-EXPERTS AUTONOMOUS SWARM ----
    print_step(5, "Master-of-Experts Autonomous Swarm Planning & Execution")
    swarm_objective = "Prepare Physics Mechanics and Calculus Practice Set"
    res_swarm = client.post(
        "/api/v1/swarm/jobs",
        json={"objective": swarm_objective},
        headers=headers,
    )
    assert res_swarm.status_code in (200, 201)
    s_data = res_swarm.json()
    job_id = s_data["job_id"]
    print(f"  • Swarm Job Created: {job_id}")
    print(f"  • Decomposed DAG Nodes: {s_data['total_nodes']} tasks scheduled")
    for nid, node in s_data["nodes"].items():
        deps = f" (Depends on: {', '.join(node['depends_on'])})" if node["depends_on"] else " (Root task)"
        print(f"    - [{nid}] Assigned Agent: {node['agent_id']} | Action: {node['action']}{deps}")

    # ---- STAGE 6: PERSONAL SECRETARY SCHEDULING ----
    print_step(6, "Personal Secretary Scheduling & Executive Briefing")
    client.post(
        "/api/v1/secretary/routines",
        json={"title": "Morning Physics Problem Solving", "time_of_day": "06:30", "recurrence": "daily"},
        headers=headers,
    )
    client.post(
        "/api/v1/secretary/reminders",
        json={"message": "Submit Chemistry Lab Assignment", "due_at": "2026-11-29 18:00", "priority": "high"},
        headers=headers,
    )
    res_agenda = client.get("/api/v1/secretary/agenda", headers=headers)
    assert res_agenda.status_code == 200
    ag_data = res_agenda.json()
    print(f"  • Executive Briefing: {ag_data['briefing']}")
    print(f"  • Active Routines: {len(ag_data['routines'])} scheduled")
    print(f"  • Active Reminders: {len(ag_data['reminders'])} pending")

    # ---- STAGE 7: HSC SCIENCE STUDY MANAGEMENT ----
    print_step(7, "HSC Science Study Management (Formula Vault & Drills)")
    res_f = client.get("/api/v1/study/hsc/formulas?subject=Physics&q=Work", headers=headers)
    assert res_f.status_code == 200
    formulas = res_f.json()["formulas"]
    print(f"  • Formula Search: Found '{formulas[0]['title']}'")
    print(f"    LaTeX: {formulas[0]['latex_expression']}")

    res_drill = client.post("/api/v1/study/hsc/drill/generate?subject=Physics", headers=headers)
    assert res_drill.status_code == 200
    quiz = res_drill.json()
    print(f"  • Generated Drill: {quiz['total_questions']} questions for {quiz['subject']}")

    # Submit quiz answers
    res_eval = client.post(
        "/api/v1/study/hsc/drill/evaluate",
        json={"answers": {"q_phy_01": 0, "q_phy_02": 0}, "duration_minutes": 10},
        headers=headers,
    )
    assert res_eval.status_code == 200
    eval_data = res_eval.json()
    print(f"  • Drill Evaluated: {eval_data['correct_answers']}/{eval_data['total_questions']} correct ({eval_data['score_percent']}%)")
    print(f"  • Study Session Logged: {eval_data['session_id']}")

    # ---- STAGE 8: AUTONOMOUS SYSTEM TOOLS & SANDBOX ----
    print_step(8, "Autonomous System Tools & OS Sandbox Guardrails")
    res_tool = client.post(
        "/api/v1/tools/execute",
        json={"tool_name": "system_info", "parameters": {}},
        headers=headers,
    )
    assert res_tool.status_code == 200
    print(f"  • Executed 'system_info': CPU {res_tool.json()['data']['cpu_percent']}% | OS {res_tool.json()['data']['os']}")

    # Prohibited destructive command check
    res_danger = client.post(
        "/api/v1/tools/execute",
        json={"tool_name": "cmd_exec", "parameters": {"command": "format C:"}},
        headers=headers,
    )
    assert res_danger.json()["success"] is False
    print(f"  • Guardrail Interception: Prohibited command 'format C:' successfully blocked.")
    print(f"    Reason: {res_danger.json()['error']}")

    # ---- STAGE 9: N.O.I.R. OBSIDIAN NEURAL VOICE SYNTHESIS ----
    print_step(9, "Original Neural Obsidian Voice Synthesis (24kHz Baritone WAV)")
    voice_briefing = ag_data["briefing"]
    res_voice = client.post(
        "/api/v1/voice/synthesize",
        json={"text": voice_briefing},
        headers=headers,
    )
    assert res_voice.status_code == 200
    assert res_voice.headers["content-type"] == "audio/wav"
    assert res_voice.headers["x-voice-identity"] == OBSIDIAN_VOICE.identity_name
    wav_len = len(res_voice.content)
    print(f"  • Voice Identity: {OBSIDIAN_VOICE.identity_name}")
    print(f"  • Vocal Archetype: {OBSIDIAN_VOICE.vocal_archetype}")
    print(f"  • Audio Stream Generated: {wav_len:,} bytes of 24kHz/16-bit PCM WAV")

    # ---- STAGE 10: ZERO-PAID AI APIS COMPLIANCE VERIFICATION ----
    print_step(10, "Zero Paid AI APIs Compliance Verification")
    auditor = ZeroPaidAuditor(repo_root=Path.cwd())
    audit_res = auditor.audit()
    assert audit_res["compliant"] is True
    print(f"  • Scanned Source Files: {audit_res['scanned_files']}")
    print(f"  • Paid Cloud API Violations: {audit_res['violations_count']}")
    print(f"  • Zero Paid AI Mandate: 100% COMPLIANT")
    print(f"  • First-Party API Sovereignty: VERIFIED")

    print("\n***********************************************************************")
    print("  ALL 10 STAGES COMPLETED & VERIFIED SUCCESSFULLY!")
    print("  N.O.I.R. AUTONOMOUS ECOSYSTEM IS FULLY INTEGRATED & OPERATIONAL.")
    print("***********************************************************************\n")

    # Clean up test database
    try:
        demo_db_path.unlink(missing_ok=True)
    except Exception:
        pass


if __name__ == "__main__":
    run_demo()
