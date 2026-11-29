"""Authenticated N.O.I.R. neural voice endpoints."""
from __future__ import annotations

from pydantic import BaseModel, Field
from fastapi import APIRouter, Request, HTTPException, Response
from starlette.concurrency import run_in_threadpool

from noir.voice.engine import get_voice_engine, ObsidianVoiceEngine, VoiceModelUnavailable
from noir.voice.stt import OfflineSTTEngine

router = APIRouter()


class SynthesizeRequest(BaseModel):
    text: str = Field(min_length=1, max_length=6000)
    voice: str = "am_onyx"
    speed: float = Field(default=0.94, ge=0.80, le=1.20)


def _require_scope(request: Request, scope: str) -> None:
    scopes = getattr(request.state, "scopes", [])
    if "admin" not in scopes and scope not in scopes and "chat" not in scopes:
        raise HTTPException(status_code=403, detail=f"Lacks '{scope}' scope permission.")


@router.get("/voice/identity")
async def get_voice_identity(request: Request):
    _require_scope(request, "voice:synthesize")
    return {
        "identity": "N.O.I.R. Obsidian",
        "archetype": "Warm, low-register neural voice",
        "cadence": "Measured, calm, articulate",
        "profile": get_voice_engine().get_info(),
        "zero_paid_api": True,
        "memory_independent": True,
    }


@router.post("/voice/synthesize")
async def synthesize_speech(req: SynthesizeRequest, request: Request):
    _require_scope(request, "voice:synthesize")
    try:
        engine = get_voice_engine(req.voice, req.speed)
        wav_bytes = await run_in_threadpool(engine.synthesize, req.text)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except VoiceModelUnavailable as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc

    return Response(
        content=wav_bytes,
        media_type="audio/wav",
        headers={
            "Content-Disposition": 'inline; filename="noir-obsidian-voice.wav"',
            "X-Voice-Identity": "N.O.I.R. Obsidian",
            "X-Voice-Engine": "Kokoro-ONNX",
        },
    )


@router.post("/voice/transcribe")
async def transcribe_speech(request: Request):
    _require_scope(request, "voice:transcribe")
    audio_bytes = await request.body()
    result = OfflineSTTEngine().transcribe(audio_bytes)
    if not result.get("success"):
        raise HTTPException(status_code=400, detail=result.get("error", "Transcription failed"))
    return result
