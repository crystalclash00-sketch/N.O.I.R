"""First-Party API Routes for N.O.I.R. Obsidian Neural Voice."""

from __future__ import annotations

from typing import Optional
from pydantic import BaseModel
from fastapi import APIRouter, Request, HTTPException, Response

from noir.voice.engine import ObsidianVoiceEngine
from noir.voice.stt import OfflineSTTEngine
from noir.voice.identity import OBSIDIAN_VOICE

router = APIRouter()


class SynthesizeRequest(BaseModel):
    text: str


@router.get("/voice/identity")
async def get_voice_identity(request: Request):
    """Retrieve N.O.I.R. Obsidian Voice profile, acoustic metrics, and parameters."""
    return {
        "identity": OBSIDIAN_VOICE.identity_name,
        "archetype": OBSIDIAN_VOICE.vocal_archetype,
        "cadence": OBSIDIAN_VOICE.cadence,
        "profile": OBSIDIAN_VOICE.to_dict(),
        "zero_paid_api": True,
        "memory_independent": True,
    }


@router.post("/voice/synthesize")
async def synthesize_speech(req: SynthesizeRequest, request: Request):
    """Synthesize text into Obsidian Baritone RIFF/WAV streaming audio."""
    scopes = getattr(request.state, "scopes", [])
    if "admin" not in scopes and "voice:synthesize" not in scopes and "chat" not in scopes:
        raise HTTPException(status_code=403, detail="Lacks 'voice:synthesize' scope permission.")

    if not req.text.strip():
        raise HTTPException(status_code=400, detail="Field 'text' must not be empty.")

    engine = ObsidianVoiceEngine()
    wav_bytes = engine.synthesize(req.text)

    return Response(
        content=wav_bytes,
        media_type="audio/wav",
        headers={
            "Content-Disposition": "inline; filename=obsidian_voice.wav",
            "X-Voice-Identity": OBSIDIAN_VOICE.identity_name,
            "X-Vocal-Archetype": OBSIDIAN_VOICE.vocal_archetype,
        },
    )


@router.post("/voice/transcribe")
async def transcribe_speech(request: Request):
    """Transcribe raw or WAV audio bytes completely offline."""
    scopes = getattr(request.state, "scopes", [])
    if "admin" not in scopes and "voice:transcribe" not in scopes and "chat" not in scopes:
        raise HTTPException(status_code=403, detail="Lacks 'voice:transcribe' scope permission.")

    audio_bytes = await request.body()
    stt = OfflineSTTEngine()
    result = stt.transcribe(audio_bytes)

    if not result.get("success"):
        raise HTTPException(status_code=400, detail=result.get("error", "Transcription failed"))

    return result
