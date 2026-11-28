"""N.O.I.R. Personal Secretary API Routes."""

from __future__ import annotations

from typing import Optional
from pydantic import BaseModel
from fastapi import APIRouter, Request, HTTPException

from noir.secretary.manager import SecretaryManager

router = APIRouter()


class CreateRoutineRequest(BaseModel):
    title: str
    time_of_day: str
    recurrence: str = "daily"


class CreateReminderRequest(BaseModel):
    message: str
    due_at: str
    priority: str = "normal"


@router.get("/secretary/agenda")
async def get_agenda(request: Request):
    """Retrieve full unified daily agenda."""
    user_id = getattr(request.state, "user_id", None)
    db = getattr(request.app.state, "db", None)
    mgr = SecretaryManager(db=db)
    agenda = mgr.get_daily_agenda(user_id)
    return agenda


@router.get("/secretary/routines")
async def list_routines(request: Request):
    """List recurring routines."""
    user_id = getattr(request.state, "user_id", None)
    db = getattr(request.app.state, "db", None)
    mgr = SecretaryManager(db=db)
    routines = mgr.list_routines(user_id)
    return {"routines": routines, "total": len(routines)}


@router.post("/secretary/routines", status_code=201)
async def create_routine(req: CreateRoutineRequest, request: Request):
    """Add a new recurring routine."""
    user_id = getattr(request.state, "user_id", None)
    scopes = getattr(request.state, "scopes", [])
    if "admin" not in scopes and "secretary:write" not in scopes:
        raise HTTPException(status_code=403, detail="Lacks 'secretary:write' scope permission.")

    db = getattr(request.app.state, "db", None)
    mgr = SecretaryManager(db=db)
    routine = mgr.add_routine(
        user_id=user_id,
        title=req.title,
        time_of_day=req.time_of_day,
        recurrence=req.recurrence,
    )
    return routine


@router.get("/secretary/reminders")
async def list_reminders(request: Request, include_completed: bool = False):
    """List active reminders."""
    user_id = getattr(request.state, "user_id", None)
    db = getattr(request.app.state, "db", None)
    mgr = SecretaryManager(db=db)
    reminders = mgr.list_reminders(user_id, include_completed=include_completed)
    return {"reminders": reminders, "total": len(reminders)}


@router.post("/secretary/reminders", status_code=201)
async def create_reminder(req: CreateReminderRequest, request: Request):
    """Create a new deadline reminder."""
    user_id = getattr(request.state, "user_id", None)
    scopes = getattr(request.state, "scopes", [])
    if "admin" not in scopes and "secretary:write" not in scopes:
        raise HTTPException(status_code=403, detail="Lacks 'secretary:write' scope permission.")

    db = getattr(request.app.state, "db", None)
    mgr = SecretaryManager(db=db)
    reminder = mgr.add_reminder(
        user_id=user_id,
        message=req.message,
        due_at=req.due_at,
        priority=req.priority,
    )
    return reminder


@router.post("/secretary/reminders/{reminder_id}/complete")
async def complete_reminder(reminder_id: str, request: Request):
    """Mark a reminder as completed."""
    user_id = getattr(request.state, "user_id", None)
    scopes = getattr(request.state, "scopes", [])
    if "admin" not in scopes and "secretary:write" not in scopes:
        raise HTTPException(status_code=403, detail="Lacks 'secretary:write' scope permission.")

    db = getattr(request.app.state, "db", None)
    mgr = SecretaryManager(db=db)
    success = mgr.complete_reminder(reminder_id, user_id)
    if not success:
        raise HTTPException(status_code=404, detail="Reminder not found or already completed.")
    return {"status": "completed", "reminder_id": reminder_id}
