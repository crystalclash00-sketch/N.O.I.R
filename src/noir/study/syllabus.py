"""N.O.I.R. HSC Science Syllabus & Revision Tracker.

Implements spaced-repetition prioritization, topic mastery tracking,
and syllabus coverage analytics for Physics, Chemistry, Math, and Biology.
"""

from __future__ import annotations

from datetime import datetime, timezone
from typing import Dict, List, Any, Optional
from backend.db.database import Database, get_database


DEFAULT_HSC_TOPICS = [
    # Physics 1st Paper
    {"topic_id": "top_phy1_01", "subject": "Physics", "paper": 1, "chapter": "Vectors", "title": "Dot & Cross Product and Resolution of Vectors", "difficulty": "medium", "mastery_score": 0.4},
    {"topic_id": "top_phy1_02", "subject": "Physics", "paper": 1, "chapter": "Newtonian Mechanics", "title": "Conservation of Momentum & Banking of Roads", "difficulty": "hard", "mastery_score": 0.3},
    {"topic_id": "top_phy1_03", "subject": "Physics", "paper": 1, "chapter": "Work, Energy & Power", "title": "Spring Potential Energy & Variable Work", "difficulty": "medium", "mastery_score": 0.5},
    {"topic_id": "top_phy1_04", "subject": "Physics", "paper": 1, "chapter": "Gravitation", "title": "Escape Velocity & Kepler's Laws", "difficulty": "medium", "mastery_score": 0.45},
    {"topic_id": "top_phy1_05", "subject": "Physics", "paper": 1, "chapter": "Periodic Motion", "title": "Simple Harmonic Motion & Compound Pendulum", "difficulty": "hard", "mastery_score": 0.25},
    # Physics 2nd Paper
    {"topic_id": "top_phy2_01", "subject": "Physics", "paper": 2, "chapter": "Thermodynamics", "title": "Carnot Engine Efficiency & Entropy", "difficulty": "hard", "mastery_score": 0.35},
    {"topic_id": "top_phy2_02", "subject": "Physics", "paper": 2, "chapter": "Current Electricity", "title": "Wheatstone Bridge & Potentiometer", "difficulty": "medium", "mastery_score": 0.5},
    {"topic_id": "top_phy2_03", "subject": "Physics", "paper": 2, "chapter": "Modern Physics", "title": "Photoelectric Effect & Mass-Energy Equivalence", "difficulty": "medium", "mastery_score": 0.4},

    # Chemistry 1st Paper
    {"topic_id": "top_ch1_01", "subject": "Chemistry", "paper": 1, "chapter": "Qualitative Chemistry", "title": "Bohr Model, Quantum Numbers & Solubility Product", "difficulty": "hard", "mastery_score": 0.35},
    {"topic_id": "top_ch1_02", "subject": "Chemistry", "paper": 1, "chapter": "Periodic Table", "title": "Ionization Energy & Fajan's Polarization Rule", "difficulty": "medium", "mastery_score": 0.4},
    {"topic_id": "top_ch1_03", "subject": "Chemistry", "paper": 1, "chapter": "Chemical Changes", "title": "Le Chatelier's Principle & Buffer Solutions", "difficulty": "hard", "mastery_score": 0.3},
    # Chemistry 2nd Paper
    {"topic_id": "top_ch2_01", "subject": "Chemistry", "paper": 2, "chapter": "Organic Chemistry", "title": "Aromatic Electrophilic Substitution & Reaction Mechanisms", "difficulty": "hard", "mastery_score": 0.2},
    {"topic_id": "top_ch2_02", "subject": "Chemistry", "paper": 2, "chapter": "Quantitative Chemistry", "title": "Acid-Base Titration & Redox Stoichiometry", "difficulty": "medium", "mastery_score": 0.5},
    {"topic_id": "top_ch2_03", "subject": "Chemistry", "paper": 2, "chapter": "Electrochemistry", "title": "Nernst Equation & Standard Electrode Potentials", "difficulty": "hard", "mastery_score": 0.35},

    # Higher Mathematics 1st Paper
    {"topic_id": "top_m1_01", "subject": "Higher Mathematics", "paper": 1, "chapter": "Matrices", "title": "Matrix Inversion & System of Linear Equations", "difficulty": "easy", "mastery_score": 0.7},
    {"topic_id": "top_m1_02", "subject": "Higher Mathematics", "paper": 1, "chapter": "Straight Lines", "title": "Angle Between Two Lines & Distance Formula", "difficulty": "medium", "mastery_score": 0.5},
    {"topic_id": "top_m1_03", "subject": "Higher Mathematics", "paper": 1, "chapter": "Circles", "title": "Tangent and Normal Equations to a Circle", "difficulty": "medium", "mastery_score": 0.45},
    {"topic_id": "top_m1_04", "subject": "Higher Mathematics", "paper": 1, "chapter": "Differentiation", "title": "Successive Differentiation & Leibniz's Theorem", "difficulty": "hard", "mastery_score": 0.3},
    {"topic_id": "top_m1_05", "subject": "Higher Mathematics", "paper": 1, "chapter": "Integration", "title": "Definite Integrals & Area Under Curves", "difficulty": "hard", "mastery_score": 0.25},
    # Higher Mathematics 2nd Paper
    {"topic_id": "top_m2_01", "subject": "Higher Mathematics", "paper": 2, "chapter": "Complex Numbers", "title": "Modulus, Argument & Polar Form Representation", "difficulty": "medium", "mastery_score": 0.55},
    {"topic_id": "top_m2_02", "subject": "Higher Mathematics", "paper": 2, "chapter": "Conics", "title": "Parabola, Ellipse & Hyperbola Geometric Properties", "difficulty": "hard", "mastery_score": 0.3},

    # Biology 1st & 2nd Paper
    {"topic_id": "top_bio_01", "subject": "Biology", "paper": 1, "chapter": "Cell & Molecular Biology", "title": "DNA Replication & Protein Synthesis", "difficulty": "medium", "mastery_score": 0.6},
    {"topic_id": "top_bio_02", "subject": "Biology", "paper": 1, "chapter": "Plant Physiology", "title": "Calvin Cycle (C3), C4 Pathway & Glycolysis", "difficulty": "hard", "mastery_score": 0.35},
    {"topic_id": "top_bio_03", "subject": "Biology", "paper": 2, "chapter": "Animal Physiology", "title": "Human Cardiac Cycle & Nephron Ultrafiltration", "difficulty": "medium", "mastery_score": 0.5},
    {"topic_id": "top_bio_04", "subject": "Biology", "paper": 2, "chapter": "Genetics", "title": "Mendelian Inheritance & Sex-Linked Disorders", "difficulty": "medium", "mastery_score": 0.45},
]


class HSCSyllabusTracker:
    """Tracks syllabus completion, topic mastery, and revision schedules."""

    def __init__(self, db: Optional[Database] = None):
        self.db = db or get_database()
        self._ensure_seeded()

    def _ensure_seeded(self) -> None:
        with self.db.connection() as conn:
            cur = conn.execute("SELECT COUNT(*) as cnt FROM hsc_syllabus_topics;")
            if cur.fetchone()["cnt"] == 0:
                now = datetime.now(timezone.utc).isoformat()
                for t in DEFAULT_HSC_TOPICS:
                    conn.execute(
                        """
                        INSERT INTO hsc_syllabus_topics (topic_id, subject, paper, chapter, title, difficulty, mastery_score, last_revised_at)
                        VALUES (?, ?, ?, ?, ?, ?, ?, ?);
                        """,
                        (t["topic_id"], t["subject"], t["paper"], t["chapter"], t["title"], t["difficulty"], t["mastery_score"], now),
                    )
                conn.commit()

    def get_topics(self, subject: Optional[str] = None, paper: Optional[int] = None) -> List[Dict[str, Any]]:
        """Retrieve syllabus topics filtered by subject and paper."""
        sql = "SELECT topic_id, subject, paper, chapter, title, difficulty, mastery_score, last_revised_at FROM hsc_syllabus_topics WHERE 1=1"
        params: List[Any] = []
        if subject:
            sql += " AND LOWER(subject) = LOWER(?)"
            params.append(subject)
        if paper:
            sql += " AND paper = ?"
            params.append(paper)
        sql += " ORDER BY subject ASC, paper ASC, chapter ASC, topic_id ASC;"

        with self.db.connection() as conn:
            rows = conn.execute(sql, params).fetchall()
        return [dict(r) for r in rows]

    def update_mastery(self, topic_id: str, new_score: float) -> bool:
        """Update mastery score (clamped between 0.0 and 1.0) and record revision timestamp."""
        clamped = max(0.0, min(1.0, round(new_score, 2)))
        now = datetime.now(timezone.utc).isoformat()
        with self.db.connection() as conn:
            cursor = conn.execute(
                "UPDATE hsc_syllabus_topics SET mastery_score = ?, last_revised_at = ? WHERE topic_id = ?;",
                (clamped, now, topic_id),
            )
            conn.commit()
            return cursor.rowcount > 0

    def get_spaced_repetition_queue(self, subject: Optional[str] = None, limit: int = 5) -> List[Dict[str, Any]]:
        """Identify high-priority topics requiring revision based on lowest mastery and oldest revision."""
        sql = """
        SELECT topic_id, subject, paper, chapter, title, difficulty, mastery_score, last_revised_at
        FROM hsc_syllabus_topics
        WHERE 1=1
        """
        params: List[Any] = []
        if subject:
            sql += " AND LOWER(subject) = LOWER(?)"
            params.append(subject)

        sql += " ORDER BY mastery_score ASC, last_revised_at ASC LIMIT ?;"
        params.append(limit)

        with self.db.connection() as conn:
            rows = conn.execute(sql, params).fetchall()
        return [dict(r) for r in rows]

    def get_progress_overview(self) -> Dict[str, Any]:
        """Generate high-level completion statistics by subject."""
        with self.db.connection() as conn:
            rows = conn.execute(
                """
                SELECT subject, COUNT(*) as total_topics, AVG(mastery_score) as avg_mastery
                FROM hsc_syllabus_topics
                GROUP BY subject;
                """
            ).fetchall()

        overview = {}
        for r in rows:
            overview[r["subject"]] = {
                "total_topics": r["total_topics"],
                "avg_mastery_percent": round(r["avg_mastery"] * 100, 1),
            }
        return overview
