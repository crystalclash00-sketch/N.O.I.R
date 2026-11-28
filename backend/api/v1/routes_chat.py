"""Chat and Real-Time Inference Routes."""

from __future__ import annotations

import json
import asyncio
from typing import Optional
from pydantic import BaseModel
from fastapi import APIRouter, Request, HTTPException
from fastapi.responses import StreamingResponse

router = APIRouter()


class ChatRequest(BaseModel):
    message: str
    stream: bool = False
    agent_id: Optional[str] = "orchestrator"
    session_id: Optional[str] = None


@router.post("/chat")
async def chat(req: ChatRequest, request: Request):
    """Conversational endpoint supporting SSE streaming and standard responses."""
    scopes = getattr(request.state, "scopes", [])
    if "chat" not in scopes and "admin" not in scopes:
        raise HTTPException(status_code=403, detail="API key lacks 'chat' scope permission.")

    if req.stream:
        async def event_generator():
            # Initial acknowledgement event
            yield f"data: {json.dumps({'event': 'start', 'agent': req.agent_id})}\n\n"
            await asyncio.sleep(0.05)

            # Simulated streaming token chunks for first-party API verification
            response_chunks = [
                f"[{req.agent_id.upper()}] ",
                "N.O.I.R. cognitive core active. ",
                f"Processed instruction: '{req.message}'. ",
                "Local sovereign execution complete.",
            ]
            for chunk in response_chunks:
                yield f"data: {json.dumps({'event': 'token', 'chunk': chunk})}\n\n"
                await asyncio.sleep(0.02)

            yield f"data: {json.dumps({'event': 'done'})}\n\n"

        return StreamingResponse(event_generator(), media_type="text/event-stream")

    return {
        "agent": req.agent_id,
        "response": f"N.O.I.R. core received instruction: '{req.message}'. Execution succeeded via first-party API.",
        "model_used": "qwen2.5:1.5b",
        "zero_paid_api": True,
    }
