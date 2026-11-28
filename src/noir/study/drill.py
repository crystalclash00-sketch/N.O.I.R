"""N.O.I.R. HSC Exam Drill & Practice Question Engine.

Generates structured conceptual and numerical drills for HSC Science,
evaluates responses, and logs study sessions with automated mastery scoring.
"""

from __future__ import annotations

import uuid
from datetime import datetime, timezone
from typing import Dict, List, Any, Optional

from backend.db.database import Database, get_database
from noir.study.syllabus import HSCSyllabusTracker


DRILL_QUESTION_BANK = [
    {
        "question_id": "q_phy_01",
        "subject": "Physics",
        "chapter": "Vectors",
        "topic_id": "top_phy1_01",
        "question": "If vector A = 2i + 3j - k and vector B = -i + 2j + 4k, calculate their scalar product A · B.",
        "options": ["0", "2", "4", "-8"],
        "correct_option_index": 0,
        "explanation": "A · B = (2)(-1) + (3)(2) + (-1)(4) = -2 + 6 - 4 = 0. The vectors are perpendicular.",
    },
    {
        "question_id": "q_phy_02",
        "subject": "Physics",
        "chapter": "Newtonian Mechanics",
        "topic_id": "top_phy1_02",
        "question": "A vehicle of mass 1200 kg travels along a curved road of radius 100 m banked at angle theta. What is the ideal banking speed v without friction?",
        "options": ["v = sqrt(r * g * tan(theta))", "v = sqrt(r * g * sin(theta))", "v = r * g / tan(theta)", "v = m * g * r"],
        "correct_option_index": 0,
        "explanation": "For banking without lateral friction, tan(theta) = v^2 / (r * g), giving v = sqrt(r * g * tan(theta)).",
    },
    {
        "question_id": "q_chem_01",
        "subject": "Chemistry",
        "chapter": "Chemical Changes",
        "topic_id": "top_ch1_03",
        "question": "What happens to the pH of an acidic buffer solution containing CH3COOH and CH3COONa when a small amount of strong acid (HCl) is added?",
        "options": [
            "pH remains virtually constant",
            "pH drops to 1.0 instantly",
            "pH increases sharply",
            "Buffer precipitates completely"
        ],
        "correct_option_index": 0,
        "explanation": "Acetate ions (CH3COO-) react with added H+ to form weak acetic acid, preserving the pH ratio.",
    },
    {
        "question_id": "q_math_01",
        "subject": "Higher Mathematics",
        "chapter": "Differentiation",
        "topic_id": "top_m1_04",
        "question": "Find the derivative of f(x) = x * ln(x) with respect to x.",
        "options": ["1 + ln(x)", "ln(x)", "1/x", "x + 1/x"],
        "correct_option_index": 0,
        "explanation": "By product rule: d/dx [x * ln(x)] = (1)(ln(x)) + (x)(1/x) = ln(x) + 1.",
    },
    {
        "question_id": "q_bio_01",
        "subject": "Biology",
        "chapter": "Genetics",
        "topic_id": "top_bio_04",
        "question": "In a cross between two heterozygous individuals (Aa x Aa) exhibiting complete dominance, what is the expected genotypic ratio?",
        "options": ["1 AA : 2 Aa : 1 aa", "3 dominant : 1 recessive", "9 : 3 : 3 : 1", "1 : 1"],
        "correct_option_index": 0,
        "explanation": "The genotypic ratio is 1 AA : 2 Aa : 1 aa (25% homozygous dominant, 50% heterozygous, 25% homozygous recessive).",
    },
]


class HSCExamDrill:
    """Manages question generation, quiz evaluation, and session logging."""

    def __init__(self, db: Optional[Database] = None):
        self.db = db or get_database()
        self.syllabus = HSCSyllabusTracker(db=self.db)

    def generate_quiz(self, subject: Optional[str] = None, num_questions: int = 3) -> Dict[str, Any]:
        """Generate a customized practice quiz."""
        questions = DRILL_QUESTION_BANK
        if subject:
            questions = [q for q in questions if q["subject"].lower() == subject.lower()]

        selected = questions[:num_questions]
        quiz_id = f"qiz_{uuid.uuid4().hex[:10]}"

        # Strip answers from client-facing questions
        client_questions = []
        for q in selected:
            client_questions.append({
                "question_id": q["question_id"],
                "subject": q["subject"],
                "chapter": q["chapter"],
                "topic_id": q["topic_id"],
                "question": q["question"],
                "options": q["options"],
            })

        return {
            "quiz_id": quiz_id,
            "subject": subject or "Combined Science",
            "total_questions": len(client_questions),
            "questions": client_questions,
        }

    def evaluate_quiz(
        self,
        user_id: str,
        answers: Dict[str, int],  # question_id -> chosen option index
        duration_minutes: int = 15,
    ) -> Dict[str, Any]:
        """Grade quiz responses, update topic mastery scores, and log study session."""
        bank_map = {q["question_id"]: q for q in DRILL_QUESTION_BANK}
        correct_count = 0
        total = len(answers)
        results = []

        for q_id, chosen_idx in answers.items():
            ref = bank_map.get(q_id)
            if not ref:
                continue
            is_correct = (chosen_idx == ref["correct_option_index"])
            if is_correct:
                correct_count += 1
                # Boost topic mastery
                self.syllabus.update_mastery(ref["topic_id"], 0.85)
            else:
                # Decrease topic mastery slightly to prioritize in revision queue
                self.syllabus.update_mastery(ref["topic_id"], 0.25)

            results.append({
                "question_id": q_id,
                "is_correct": is_correct,
                "correct_option_index": ref["correct_option_index"],
                "explanation": ref["explanation"],
            })

        score_fraction = round(correct_count / max(1, total), 2)
        score_percent = round(score_fraction * 100, 1)

        # Log study session
        session_id = f"ses_{uuid.uuid4().hex[:12]}"
        now = datetime.now(timezone.utc).isoformat()
        with self.db.connection() as conn:
            conn.execute(
                "INSERT OR IGNORE INTO users (user_id, username, role) VALUES (?, ?, 'user');",
                (user_id, user_id),
            )
            conn.execute(
                """
                INSERT INTO hsc_study_sessions (session_id, user_id, subject, duration_minutes, notes, score, logged_at)
                VALUES (?, ?, 'HSC Drill', ?, ?, ?, ?);
                """,
                (session_id, user_id, duration_minutes, f"Quiz Evaluation: {correct_count}/{total} correct", score_fraction, now),
            )
            conn.commit()

        return {
            "session_id": session_id,
            "score_fraction": score_fraction,
            "score_percent": score_percent,
            "correct_answers": correct_count,
            "total_questions": total,
            "question_evaluations": results,
        }
