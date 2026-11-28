"""Personal Secretary Engine for N.O.I.R.

Handles daily agenda planning, recurring routines, deadline reminders,
and intelligent briefings.
"""

from __future__ import annotations

import uuid
from datetime import datetime, timezone
from typing import Dict, List, Any, Optional

from backend.db.database import Database, get_database


class SecretaryManager:
    """Manages routines, reminders, and daily briefings for the user."""

    def __init__(self, db: Optional[Database] = None):
        self.db = db or get_database()

    def add_routine(
        self,
        user_id: str,
        title: str,
        time_of_day: str,
        recurrence: str = "daily",
    ) -> Dict[str, Any]:
        """Create a recurring routine (e.g. 06:30 Morning Physics Practice)."""
        routine_id = f"rtn_{uuid.uuid4().hex[:12]}"
        now = datetime.now(timezone.utc).isoformat()

        with self.db.connection() as conn:
            # Ensure user exists for foreign key
            conn.execute(
                "INSERT OR IGNORE INTO users (user_id, username, role) VALUES (?, ?, 'user');",
                (user_id, user_id),
            )
            conn.execute(
                """
                INSERT INTO secretary_routines (routine_id, user_id, title, recurrence, time_of_day, status, created_at)
                VALUES (?, ?, ?, ?, ?, 'active', ?);
                """,
                (routine_id, user_id, title, recurrence, time_of_day, now),
            )
            conn.commit()

        return {
            "routine_id": routine_id,
            "user_id": user_id,
            "title": title,
            "recurrence": recurrence,
            "time_of_day": time_of_day,
            "status": "active",
            "created_at": now,
        }

    def list_routines(self, user_id: str) -> List[Dict[str, Any]]:
        """List all active routines for a user ordered by time."""
        with self.db.connection() as conn:
            rows = conn.execute(
                """
                SELECT routine_id, user_id, title, recurrence, time_of_day, status, created_at
                FROM secretary_routines
                WHERE user_id = ? AND status = 'active'
                ORDER BY time_of_day ASC;
                """,
                (user_id,),
            ).fetchall()
        return [dict(r) for r in rows]

    def add_reminder(
        self,
        user_id: str,
        message: str,
        due_at: str,
        priority: str = "normal",
    ) -> Dict[str, Any]:
        """Create a time-sensitive reminder."""
        reminder_id = f"rem_{uuid.uuid4().hex[:12]}"
        now = datetime.now(timezone.utc).isoformat()

        with self.db.connection() as conn:
            conn.execute(
                "INSERT OR IGNORE INTO users (user_id, username, role) VALUES (?, ?, 'user');",
                (user_id, user_id),
            )
            conn.execute(
                """
                INSERT INTO secretary_reminders (reminder_id, user_id, message, due_at, is_completed, priority, created_at)
                VALUES (?, ?, ?, ?, 0, ?, ?);
                """,
                (reminder_id, user_id, message, due_at, priority, now),
            )
            conn.commit()

        return {
            "reminder_id": reminder_id,
            "user_id": user_id,
            "message": message,
            "due_at": due_at,
            "is_completed": False,
            "priority": priority,
            "created_at": now,
        }

    def list_reminders(self, user_id: str, include_completed: bool = False) -> List[Dict[str, Any]]:
        """List reminders for a user."""
        query = "SELECT reminder_id, user_id, message, due_at, is_completed, priority, created_at FROM secretary_reminders WHERE user_id = ?"
        params = [user_id]
        if not include_completed:
            query += " AND is_completed = 0"
        query += " ORDER BY due_at ASC;"

        with self.db.connection() as conn:
            rows = conn.execute(query, params).fetchall()
        return [
            {
                "reminder_id": r["reminder_id"],
                "user_id": r["user_id"],
                "message": r["message"],
                "due_at": r["due_at"],
                "is_completed": bool(r["is_completed"]),
                "priority": r["priority"],
                "created_at": r["created_at"],
            }
            for r in rows
        ]

    def complete_reminder(self, reminder_id: str, user_id: str) -> bool:
        """Mark a reminder as completed."""
        with self.db.connection() as conn:
            cursor = conn.execute(
                "UPDATE secretary_reminders SET is_completed = 1 WHERE reminder_id = ? AND user_id = ?;",
                (reminder_id, user_id),
            )
            conn.commit()
            return cursor.rowcount > 0

    def get_daily_agenda(self, user_id: str) -> Dict[str, Any]:
        """Compile a unified daily agenda with routines, reminders, and study goals."""
        routines = self.list_routines(user_id)
        reminders = self.list_reminders(user_id, include_completed=False)

        # Build natural language briefing summary
        total_items = len(routines) + len(reminders)
        briefing = (
            f"Good day. You have {len(routines)} scheduled daily routines and "
            f"{len(reminders)} pending deadlines/reminders on your active agenda."
        )

        return {
            "user_id": user_id,
            "generated_at": datetime.now(timezone.utc).isoformat(),
            "briefing": briefing,
            "total_items": total_items,
            "routines": routines,
            "reminders": reminders,
        }
