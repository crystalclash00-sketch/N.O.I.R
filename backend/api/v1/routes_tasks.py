"""Personal Secretary, Tasks and Reminders Routes."""

from __future__ import annotations

import uuid
from typing import Optional
from pydantic import BaseModel
from fastapi import APIRouter, Request, HTTPException

from backend.db.database import Database

router = APIRouter()


class CreateTaskRequest(BaseModel):
    title: str
    description: Optional[str] = None
    priority: int = 3
    due_date: Optional[str] = None


class UpdateTaskRequest(BaseModel):
    status: Optional[str] = None
    title: Optional[str] = None
    priority: Optional[int] = None


@router.get("/tasks")
async def list_tasks(request: Request):
    """List all scheduled tasks for the authenticated user."""
    user_id = getattr(request.state, "user_id", None)
    db = Database()
    with db.get_connection() as conn:
        cursor = conn.execute(
            "SELECT * FROM tasks WHERE user_id = ? ORDER BY priority ASC, created_at DESC;",
            (user_id,),
        )
        tasks = [dict(r) for r in cursor.fetchall()]
    return {"tasks": tasks}


@router.post("/tasks")
async def create_task(req: CreateTaskRequest, request: Request):
    """Create a new task with Personal Secretary priority scoring."""
    user_id = getattr(request.state, "user_id", None)
    task_id = f"task_{uuid.uuid4().hex[:12]}"
    db = Database()
    with db.get_connection() as conn:
        conn.execute(
            """
            INSERT INTO tasks (task_id, user_id, title, description, priority, due_date)
            VALUES (?, ?, ?, ?, ?, ?);
            """,
            (task_id, user_id, req.title, req.description, req.priority, req.due_date),
        )
        conn.commit()

    return {
        "message": "Task created successfully.",
        "task_id": task_id,
        "title": req.title,
        "priority": req.priority,
    }


@router.patch("/tasks/{task_id}")
async def update_task(task_id: str, req: UpdateTaskRequest, request: Request):
    """Update task status or completion state."""
    user_id = getattr(request.state, "user_id", None)
    db = Database()
    with db.get_connection() as conn:
        cursor = conn.execute(
            "SELECT * FROM tasks WHERE task_id = ? AND user_id = ?;",
            (task_id, user_id),
        )
        if not cursor.fetchone():
            raise HTTPException(status_code=404, detail="Task not found.")

        if req.status:
            completed_at = "CURRENT_TIMESTAMP" if req.status == "completed" else "NULL"
            conn.execute(
                f"UPDATE tasks SET status = ?, completed_at = {completed_at} WHERE task_id = ?;",
                (req.status, task_id),
            )
        conn.commit()

    return {"message": "Task updated successfully.", "task_id": task_id, "status": req.status}
