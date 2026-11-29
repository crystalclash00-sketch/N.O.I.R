"""Authenticated N.O.I.R. neural voice endpoints."""
from __future__ import annotations

import os

from pydantic import BaseModel, Field
from fastapi import APIRouter, Request, HTTPException, Response
from fastapi.responses import StreamingResponse
from starlette.concurrency import run_in_threadpool

from noir.voice.engine import DEFAULT_SPEED, DEFAULT_VOICE, get_voice_engine, VoiceModelUnavailable
from noir.voice.elevenlabs import ElevenLabsVoiceEngine, ElevenLabsUnavailable
from noir.voice.fish_audio import FishAudioVoiceEngine, FishAudioUnavailable
from noir.voice.stt import OfflineSTTEngine, SpeechRecognitionUnavailable

router = APIRouter()


class SynthesizeRequest(BaseModel):
    text: str = Field(min_length=1, max_length=6000)
    voice: str = DEFAULT_VOICE
    speed: float = Field(default=DEFAULT_SPEED, ge=0.80, le=1.20)
    # Local-first is essential: the desktop/mobile client can send only {text}
    # and must never accidentally depend on a paid provider credential.
    engine: str = Field(default="local", pattern="^(local|elevenlabs|fish_audio)$")
    consent_external: bool = False
    fish_voice_id: str | None = Field(default=None, max_length=128)


def _require_scope(request: Request, scope: str) -> None:
    scopes = getattr(request.state, "scopes", [])
    if "admin" not in scopes and scope not in scopes and "chat" not in scopes:
        raise HTTPException(status_code=403, detail=f"Lacks '{scope}' scope permission.")


@router.get("/voice/identity")
async def get_voice_identity(request: Request):
    _require_scope(request, "voice:synthesize")
    elevenlabs_configured = bool(os.getenv("ELEVENLABS_API_KEY"))
    return {
        "identity": "N.O.I.R. Eldrin",
        "archetype": "Eldrin neural voice with measured conversational delivery",
        "cadence": "Continuous, measured, conversational",
        "profile": get_voice_engine().get_info(),
        "default_engine": "elevenlabs" if elevenlabs_configured else "local",
        "optional_elevenlabs": {
            "available": elevenlabs_configured,
            "credential_configured": elevenlabs_configured,
            "voice_id_configured": bool(os.getenv("ELEVENLABS_VOICE_ID")),
            "voice_id_env": "ELEVENLABS_VOICE_ID",
            "requires_explicit_external_consent": True,
        },
        "fish_audio": FishAudioVoiceEngine().get_info(),
        "local_voice_zero_paid_api": True,
        "external_voice_requires_opt_in": True,
        "memory_independent": True,
    }


@router.post("/voice/synthesize")
async def synthesize_speech(req: SynthesizeRequest, request: Request):
    _require_scope(request, "voice:synthesize")
    if req.engine == "elevenlabs":
        if not req.consent_external:
            raise HTTPException(
                status_code=400,
                detail="ElevenLabs sends the text being spoken to an external service. Set consent_external=true to use it.",
            )
        try:
            engine = ElevenLabsVoiceEngine(speed=req.speed)
            audio_bytes = await run_in_threadpool(engine.synthesize, req.text)
        except ValueError as exc:
            raise HTTPException(status_code=400, detail=str(exc)) from exc
        except ElevenLabsUnavailable as exc:
            raise HTTPException(status_code=503, detail=str(exc)) from exc
        return Response(
            content=audio_bytes,
            media_type="audio/mpeg",
            headers={
                "Content-Disposition": 'inline; filename="noir-obsidian-voice.mp3"',
                "X-Voice-Identity": "N.O.I.R. Obsidian",
                "X-Voice-Engine": "ElevenLabs",
            },
        )

    if req.engine == "fish_audio":
        if not req.consent_external:
            raise HTTPException(status_code=400, detail="Fish Audio sends the text being spoken to an external service. Set consent_external=true to use it.")
        try:
            engine = FishAudioVoiceEngine(voice_id=req.fish_voice_id, speed=req.speed)
            audio_bytes = await run_in_threadpool(engine.synthesize, req.text)
        except ValueError as exc:
            raise HTTPException(status_code=400, detail=str(exc)) from exc
        except FishAudioUnavailable as exc:
            raise HTTPException(status_code=503, detail=str(exc)) from exc
        return Response(content=audio_bytes, media_type="audio/mpeg", headers={
            "Content-Disposition": 'inline; filename="noir-fish-audio.mp3"',
            "X-Voice-Identity": "N.O.I.R. Obsidian",
            "X-Voice-Engine": "Fish Audio",
        })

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



@router.post("/voice/synthesize/stream")
async def stream_speech(req: SynthesizeRequest, request: Request):
    """Stream ElevenLabs audio chunks instead of waiting for a complete MP3."""
    _require_scope(request, "voice:synthesize")
    if req.engine != "elevenlabs":
        raise HTTPException(status_code=400, detail="Streaming speech is currently available for the ElevenLabs engine.")
    if not req.consent_external:
        raise HTTPException(
            status_code=400,
            detail="ElevenLabs sends the text being spoken to an external service. Set consent_external=true to use it.",
        )
    engine = ElevenLabsVoiceEngine(speed=req.speed)
    if not engine.api_key:
        raise HTTPException(status_code=503, detail="ElevenLabs is not configured on the N.O.I.R. backend host.")
    return StreamingResponse(
        engine.stream(req.text),
        media_type="audio/mpeg",
        headers={
            "Cache-Control": "no-store, no-transform",
            "X-Accel-Buffering": "no",
            "X-Voice-Identity": "N.O.I.R. Eldrin",
            "X-Voice-Engine": "ElevenLabs-Flash-Streaming",
        },
    )


@router.post("/voice/transcribe")
async def transcribe_speech(request: Request):
    _require_scope(request, "voice:transcribe")
    audio_bytes = await request.body()
    try:
        result = await run_in_threadpool(OfflineSTTEngine().transcribe, audio_bytes)
    except SpeechRecognitionUnavailable as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc
    if not result.get("success"):
        raise HTTPException(status_code=400, detail=result.get("error", "Transcription failed"))
    return result
