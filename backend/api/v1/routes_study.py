"""N.O.I.R. HSC Science Study API Routes."""

from __future__ import annotations

from typing import Optional, Dict
from pydantic import BaseModel
from fastapi import APIRouter, Request, HTTPException

from noir.study.formula_vault import HSCFormulaVault
from noir.study.syllabus import HSCSyllabusTracker
from noir.study.drill import HSCExamDrill

router = APIRouter()


class EvaluateDrillRequest(BaseModel):
    answers: Dict[str, int]
    duration_minutes: int = 15


@router.get("/study/hsc/formulas")
async def search_formulas(
    request: Request,
    q: str = "",
    subject: Optional[str] = None,
    chapter: Optional[str] = None,
):
    """Search HSC formula vault by query, subject, or chapter."""
    db = getattr(request.app.state, "db", None)
    vault = HSCFormulaVault(db=db)
    formulas = vault.search(query=q, subject=subject, chapter=chapter)
    return {"formulas": formulas, "total": len(formulas)}


@router.get("/study/hsc/formulas/{formula_id}")
async def get_formula(formula_id: str, request: Request):
    """Retrieve formula details by ID."""
    db = getattr(request.app.state, "db", None)
    vault = HSCFormulaVault(db=db)
    formula = vault.get_formula(formula_id)
    if not formula:
        raise HTTPException(status_code=404, detail="Formula not found")
    return formula


@router.get("/study/hsc/syllabus")
async def get_syllabus(
    request: Request,
    subject: Optional[str] = None,
    paper: Optional[int] = None,
):
    """Retrieve syllabus topics filtered by subject and paper."""
    db = getattr(request.app.state, "db", None)
    tracker = HSCSyllabusTracker(db=db)
    topics = tracker.get_topics(subject=subject, paper=paper)
    return {"topics": topics, "total": len(topics)}


@router.get("/study/hsc/revision-queue")
async def get_revision_queue(
    request: Request,
    subject: Optional[str] = None,
    limit: int = 5,
):
    """Retrieve spaced repetition revision queue based on mastery."""
    db = getattr(request.app.state, "db", None)
    tracker = HSCSyllabusTracker(db=db)
    queue = tracker.get_spaced_repetition_queue(subject=subject, limit=limit)
    return {"revision_queue": queue, "total": len(queue)}


@router.get("/study/hsc/progress")
async def get_progress(request: Request):
    """Retrieve overall subject mastery summary."""
    db = getattr(request.app.state, "db", None)
    tracker = HSCSyllabusTracker(db=db)
    overview = tracker.get_progress_overview()
    return {"progress": overview}


@router.post("/study/hsc/drill/generate")
async def generate_drill(request: Request, subject: Optional[str] = None, num_questions: int = 3):
    """Generate practice questions for a subject."""
    db = getattr(request.app.state, "db", None)
    drill = HSCExamDrill(db=db)
    quiz = drill.generate_quiz(subject=subject, num_questions=num_questions)
    return quiz


@router.post("/study/hsc/drill/evaluate")
async def evaluate_drill(req: EvaluateDrillRequest, request: Request):
    """Submit quiz answers, receive grade and update mastery."""
    user_id = getattr(request.state, "user_id", None)
    scopes = getattr(request.state, "scopes", [])
    if "admin" not in scopes and "study:write" not in scopes:
        raise HTTPException(status_code=403, detail="Lacks 'study:write' scope permission.")

    db = getattr(request.app.state, "db", None)
    drill = HSCExamDrill(db=db)
    result = drill.evaluate_quiz(user_id=user_id, answers=req.answers, duration_minutes=req.duration_minutes)
    return result
