"""Cross-Device Encrypted Synchronization Routes."""

from __future__ import annotations

import uuid
from typing import Optional
from pydantic import BaseModel
from fastapi import APIRouter, Request, HTTPException

from backend.db.database import Database

router = APIRouter()


class SyncPushRequest(BaseModel):
    device_id: str
    entity_type: str
    encrypted_delta: str  # Client-side AES-GCM encrypted payload


@router.post("/sync/push")
async def sync_push(req: SyncPushRequest, request: Request):
    """Push an encrypted delta mutation from a client device."""
    user_id = getattr(request.state, "user_id", None)
    sync_id = f"sync_{uuid.uuid4().hex[:12]}"
    db = Database()
    with db.get_connection() as conn:
        conn.execute(
            """
            INSERT INTO sync_queue (sync_id, user_id, device_id, entity_type, encrypted_delta)
            VALUES (?, ?, ?, ?, ?);
            """,
            (sync_id, user_id, req.device_id, req.entity_type, req.encrypted_delta),
        )
        conn.commit()

    return {
        "message": "Delta pushed to sync relay.",
        "sync_id": sync_id,
        "processed": True,
    }


@router.get("/sync/pull")
async def sync_pull(request: Request, since: Optional[str] = None):
    """Pull pending encrypted synchronization deltas for registered devices."""
    user_id = getattr(request.state, "user_id", None)
    db = Database()
    with db.get_connection() as conn:
        if since:
            cursor = conn.execute(
                "SELECT * FROM sync_queue WHERE user_id = ? AND created_at > ? ORDER BY created_at ASC;",
                (user_id, since),
            )
        else:
            cursor = conn.execute(
                "SELECT * FROM sync_queue WHERE user_id = ? ORDER BY created_at ASC LIMIT 100;",
                (user_id,),
            )
        deltas = [dict(r) for r in cursor.fetchall()]

    return {"deltas": deltas, "count": len(deltas)}
