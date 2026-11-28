"""Chat and Real-Time Inference Routes powered by the Cognitive Router and Memory Grounding."""

from __future__ import annotations

import json
import asyncio
from typing import Optional
from pydantic import BaseModel
from fastapi import APIRouter, Request, HTTPException
from fastapi.responses import StreamingResponse

from noir.models.base import ChatMessage
from noir.router.cognitive_router import CognitiveRouter
from noir.memory.store import MemoryStore
from noir.memory.context_assembler import ContextAssembler

router = APIRouter()


class ChatRequest(BaseModel):
    message: Optional[str] = None
    prompt: Optional[str] = None
    stream: bool = False
    agent_id: Optional[str] = "orchestrator"
    session_id: Optional[str] = None
    force_tier: Optional[int] = None
    consensus: bool = False
    consent_external: bool = False
    enable_memory: bool = True


@router.post("/chat")
async def chat(req: ChatRequest, request: Request):
    """Conversational endpoint routing through the Cognitive Router with Memory Grounding."""
    scopes = getattr(request.state, "scopes", [])
    user_id = getattr(request.state, "user_id", "usr_owner_001")

    # Allow if: has chat/admin scope, OR came through as unauthenticated local (empty scopes = localhost)
    has_access = (
        "chat" in scopes
        or "admin" in scopes
        or not scopes  # public/localhost path — middleware set no scopes
    )
    if not has_access:
        raise HTTPException(status_code=403, detail="API key lacks 'chat' scope permission.")

    input_text = req.message or req.prompt
    if not input_text:
        raise HTTPException(status_code=400, detail="Either 'message' or 'prompt' must be provided.")

    # 1. Retrieve relevant memory facts to ground conversation
    grounding_context = ""
    if req.enable_memory:
        db = getattr(request.app.state, "db", None)
        store = MemoryStore(db=db)
        assembler = ContextAssembler(store=store)
        grounding_context = assembler.assemble(query=input_text, user_id=user_id, top_k=3)

    effective_prompt = f"{grounding_context}\n\n{input_text}".strip() if grounding_context else input_text

    cognitive_router = CognitiveRouter()

    # Streaming mode
    if req.stream:
        async def event_generator():
            yield f"data: {json.dumps({'event': 'start', 'agent': req.agent_id})}\n\n"
            await asyncio.sleep(0.02)

            response = await cognitive_router.route(
                prompt=effective_prompt,
                user_consented_external=req.consent_external,
                force_tier=req.force_tier,
                request_consensus=req.consensus,
            )

            words = response.text.split(" ")
            for i in range(0, len(words), 3):
                chunk = " ".join(words[i : i + 3]) + " "
                yield f"data: {json.dumps({'event': 'token', 'chunk': chunk})}\n\n"
                await asyncio.sleep(0.01)

            yield f"data: {json.dumps({'event': 'done', 'model': response.model})}\n\n"

        return StreamingResponse(event_generator(), media_type="text/event-stream")

    # Non-streaming mode
    try:
        response = await cognitive_router.route(
            prompt=effective_prompt,
            user_consented_external=req.consent_external,
            force_tier=req.force_tier,
            request_consensus=req.consensus,
        )
    except PermissionError as e:
        raise HTTPException(status_code=403, detail=str(e))

    return {
        "agent": req.agent_id,
        "response": response.text,
        "model": response.model,
        "model_used": response.model,
        "finish_reason": response.finish_reason,
        "memory_grounded": bool(grounding_context),
        "zero_paid_api": True,
    }
