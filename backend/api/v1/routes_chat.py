"""Chat and real token-streaming inference routes."""

from __future__ import annotations

import asyncio
import json
import logging
from typing import Optional

from pydantic import BaseModel
from fastapi import APIRouter, Request, HTTPException
from fastapi.responses import StreamingResponse

from noir.router.cognitive_router import CognitiveRouter
from noir.memory.store import MemoryStore
from noir.memory.context_assembler import ContextAssembler
from noir.skills.registry import get_default_skill_registry

router = APIRouter()
logger = logging.getLogger(__name__)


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
    skill_id: Optional[str] = None
    provider: str = "local"
    google_search: bool = False


@router.post("/chat")
async def chat(req: ChatRequest, request: Request):
    """Route a chat turn; stream mode forwards live local model chunks as SSE."""
    scopes = getattr(request.state, "scopes", [])
    user_id = getattr(request.state, "user_id", "usr_owner_001")
    if not ("chat" in scopes or "admin" in scopes or not scopes):
        raise HTTPException(status_code=403, detail="API key lacks 'chat' scope permission.")

    input_text = req.message or req.prompt
    if not input_text or not input_text.strip():
        raise HTTPException(status_code=400, detail="Either 'message' or 'prompt' must be provided.")

    grounding_context = ""
    if req.enable_memory:
        db = getattr(request.app.state, "db", None)
        store = MemoryStore(db=db)
        assembler = ContextAssembler(store=store)
        grounding_context = assembler.assemble(query=input_text, user_id=user_id, top_k=3)
    effective_prompt = f"{grounding_context}\n\n{input_text}".strip() if grounding_context else input_text
    if req.skill_id:
        skill = get_default_skill_registry().get(req.skill_id)
        if skill is None:
            raise HTTPException(status_code=404, detail="Requested skill was not found.")
        effective_prompt = (
            f"[N.O.I.R. active skill: {skill.name}]\n"
            f"{skill.instructions}\n\n{effective_prompt}"
        )
    # External providers are opt-in per request. Credentials remain on the backend.
    if req.provider != "local":
        if not req.consent_external:
            raise HTTPException(status_code=403, detail="External provider use requires explicit consent_external=true.")
        from noir.providers.gateway import ProviderUnavailable, generate as generate_external
        try:
            answer, model_name = await generate_external(
                req.provider, effective_prompt, google_search=req.google_search
            )
        except ProviderUnavailable as exc:
            raise HTTPException(status_code=502, detail=str(exc)) from exc
        return {
            "agent": req.agent_id,
            "response": answer,
            "model": model_name,
            "model_used": model_name,
            "provider": req.provider,
            "finish_reason": "stop",
            "memory_grounded": bool(grounding_context),
            "zero_paid_api": False,
        }

    cognitive_router = CognitiveRouter()

    if req.stream:
        # Do not silently stream a different provider: this endpoint currently
        # streams the local Ollama engine only. External/consensus calls use
        # the normal request path and require their own explicit consent.
        if req.force_tier == 2 or req.consensus:
            raise HTTPException(
                status_code=400,
                detail="Live streaming is currently available for the local model route only. Disable external/consensus mode or use a normal response.",
            )

        async def event_generator():
            yield f"data: {json.dumps({'event': 'start', 'agent': req.agent_id})}\n\n"
            try:
                async for chunk in cognitive_router.stream_local(effective_prompt):
                    yield f"data: {json.dumps({'event': 'token', 'chunk': chunk})}\n\n"
                yield f"data: {json.dumps({'event': 'done', 'model': 'local-ollama'})}\n\n"
            except asyncio.CancelledError:
                raise
            except Exception as exc:
                logger.exception("Local chat stream failed")
                yield f"data: {json.dumps({'event': 'error', 'message': 'Local inference failed. Check that Ollama is running and the selected model is installed.'})}\n\n"

        return StreamingResponse(
            event_generator(),
            media_type="text/event-stream",
            headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"},
        )

    try:
        response = await cognitive_router.route(
            prompt=effective_prompt,
            user_consented_external=req.consent_external,
            force_tier=req.force_tier,
            request_consensus=req.consensus,
        )
    except PermissionError as exc:
        raise HTTPException(status_code=403, detail=str(exc)) from exc
    except Exception as exc:
        logger.exception("Chat inference failed")
        raise HTTPException(status_code=502, detail="The selected inference engine failed. Check the local model service and retry.") from exc

    return {
        "agent": req.agent_id,
        "response": response.text,
        "model": response.model,
        "model_used": response.model,
        "finish_reason": response.finish_reason,
        "memory_grounded": bool(grounding_context),
        "zero_paid_api": True,
    }
