"""Independent Fish Audio TTS adapter for N.O.I.R."""
from __future__ import annotations

import os
import httpx

API_URL = "https://api.fish.audio/v1/tts"
DEFAULT_MODEL = "s2.1-pro-free"


class FishAudioUnavailable(RuntimeError):
    """Fish Audio synthesis is unavailable."""


class FishAudioVoiceEngine:
    def __init__(self, voice_id: str | None = None, speed: float = 0.92,
                 client: httpx.Client | None = None):
        if not 0.80 <= float(speed) <= 1.20:
            raise ValueError("Voice speed must be between 0.80 and 1.20.")
        self.api_key = os.getenv("FISH_API_KEY", "").strip()
        self.voice_id = (voice_id or os.getenv("FISH_AUDIO_VOICE_ID", "")).strip()
        self.model = os.getenv("FISH_AUDIO_MODEL", DEFAULT_MODEL).strip() or DEFAULT_MODEL
        self.speed = float(speed)
        self._client = client

    def synthesize(self, text: str) -> bytes:
        clean = " ".join(str(text).split())
        if not clean:
            raise ValueError("Text to speak cannot be empty.")
        if len(clean) > 6000:
            raise ValueError("Text is too long for one voice response (maximum 6000 characters).")
        if not self.api_key:
            raise FishAudioUnavailable("Set FISH_API_KEY on the N.O.I.R. backend host.")
        if not self.voice_id:
            raise FishAudioUnavailable("Set FISH_AUDIO_VOICE_ID to a voice model you are authorized to use.")
        payload = {
            "text": clean,
            "reference_id": self.voice_id,
            "format": "mp3",
            "prosody": {"speed": self.speed},
        }
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
            "model": self.model,
            "Accept": "audio/mpeg",
        }
        try:
            if self._client is not None:
                response = self._client.post(API_URL, json=payload, headers=headers, timeout=60.0)
            else:
                with httpx.Client(timeout=60.0) as client:
                    response = client.post(API_URL, json=payload, headers=headers)
            response.raise_for_status()
        except httpx.HTTPStatusError as exc:
            status = exc.response.status_code
            if status in (401, 403):
                raise FishAudioUnavailable("Fish Audio rejected the API key or voice access.") from exc
            if status == 402:
                raise FishAudioUnavailable("Fish Audio account has insufficient API credit.") from exc
            if status == 404:
                raise FishAudioUnavailable("Fish Audio voice model was not found or is not accessible.") from exc
            if status == 429:
                raise FishAudioUnavailable("Fish Audio rate limit reached. Try again shortly.") from exc
            raise FishAudioUnavailable(f"Fish Audio synthesis failed with HTTP {status}.") from exc
        except httpx.HTTPError as exc:
            raise FishAudioUnavailable("Could not reach Fish Audio. Check the backend network connection.") from exc
        if not response.content:
            raise FishAudioUnavailable("Fish Audio returned an empty audio response.")
        return response.content

    def get_info(self) -> dict[str, str | bool]:
        return {
            "engine": "Fish Audio cloud TTS",
            "voice_id_configured": bool(self.voice_id),
            "model": self.model,
            "mode": "external cloud synthesis",
            "credential_configured": bool(self.api_key),
        }
