"""Optional ElevenLabs speech synthesis for N.O.I.R.

Local Kokoro remains the default. This adapter is used only when the user
explicitly selects the ElevenLabs engine and confirms external processing.
"""
from __future__ import annotations

import os
import httpx

DEFAULT_ELEVENLABS_VOICE_ID = "6WwXjDDEMyNmFG95zycZ"  # Eldrin
DEFAULT_ELEVENLABS_MODEL = "eleven_flash_v2_5"
API_BASE = "https://api.elevenlabs.io/v1"


class ElevenLabsUnavailable(RuntimeError):
    """Raised when the optional ElevenLabs service cannot synthesize speech."""


class ElevenLabsVoiceEngine:
    def __init__(self, speed: float = 0.92, client: httpx.Client | None = None):
        if not 0.80 <= float(speed) <= 1.20:
            raise ValueError("Voice speed must be between 0.80 and 1.20.")
        self.speed = float(speed)
        self.api_key = os.getenv("ELEVENLABS_API_KEY", "").strip()
        # An explicit account voice always wins; Eldrin is only the fallback.
        self.voice_id = os.getenv("ELEVENLABS_VOICE_ID", "").strip() or DEFAULT_ELEVENLABS_VOICE_ID
        self.model_id = os.getenv("ELEVENLABS_MODEL", "").strip() or DEFAULT_ELEVENLABS_MODEL
        self._client = client

    def synthesize(self, text: str) -> bytes:
        clean = " ".join(str(text).split())
        if not clean:
            raise ValueError("Text to speak cannot be empty.")
        if len(clean) > 6000:
            raise ValueError("Text is too long for one voice response (maximum 6000 characters).")
        if not self.api_key:
            raise ElevenLabsUnavailable(
                "ElevenLabs is not configured. Set ELEVENLABS_API_KEY on the N.O.I.R. backend host."
            )
        payload = {
            "text": clean,
            "model_id": self.model_id,
            "voice_settings": {
                "stability": 0.42,
                "similarity_boost": 0.82,
                "style": 0.15,
                "use_speaker_boost": True,
                "speed": self.speed,
            },
        }
        headers = {"xi-api-key": self.api_key, "Accept": "audio/mpeg"}
        url = f"{API_BASE}/text-to-speech/{self.voice_id}"
        try:
            if self._client is not None:
                response = self._client.post(url, json=payload, headers=headers, timeout=45.0)
            else:
                with httpx.Client(timeout=45.0) as client:
                    response = client.post(url, json=payload, headers=headers)
            response.raise_for_status()
        except httpx.HTTPStatusError as exc:
            status = exc.response.status_code
            if status in (401, 403):
                raise ElevenLabsUnavailable(
                    "ElevenLabs rejected the backend credentials or voice access. Check the API key and configured voice ID."
                ) from exc
            if status == 429:
                raise ElevenLabsUnavailable("ElevenLabs rate limit or quota reached.") from exc
            raise ElevenLabsUnavailable(f"ElevenLabs synthesis failed with HTTP {status}.") from exc
        except httpx.HTTPError as exc:
            raise ElevenLabsUnavailable("Could not reach ElevenLabs. Check the backend network connection.") from exc
        if not response.content:
            raise ElevenLabsUnavailable("ElevenLabs returned an empty audio response.")
        return response.content


    async def stream(self, text: str):
        """Yield MP3 chunks as ElevenLabs synthesizes the response."""
        clean = " ".join(str(text).split())
        if not clean:
            raise ValueError("Text to speak cannot be empty.")
        if len(clean) > 6000:
            raise ValueError("Text is too long for one voice response (maximum 6000 characters).")
        if not self.api_key:
            raise ElevenLabsUnavailable(
                "ElevenLabs is not configured. Set ELEVENLABS_API_KEY on the N.O.I.R. backend host."
            )
        payload = {
            "text": clean,
            "model_id": self.model_id,
            "voice_settings": {
                "stability": 0.42,
                "similarity_boost": 0.82,
                "style": 0.15,
                "use_speaker_boost": True,
                "speed": self.speed,
            },
        }
        headers = {"xi-api-key": self.api_key, "Accept": "audio/mpeg"}
        url = f"{API_BASE}/text-to-speech/{self.voice_id}/stream"
        timeout = httpx.Timeout(45.0, connect=15.0)
        try:
            async with httpx.AsyncClient(timeout=timeout) as client:
                async with client.stream("POST", url, json=payload, headers=headers) as response:
                    response.raise_for_status()
                    async for chunk in response.aiter_bytes():
                        if chunk:
                            yield chunk
        except httpx.HTTPStatusError as exc:
            status = exc.response.status_code
            if status in (401, 403):
                raise ElevenLabsUnavailable(
                    "ElevenLabs rejected the backend credentials or voice access. Check the API key and configured voice ID."
                ) from exc
            if status == 429:
                raise ElevenLabsUnavailable("ElevenLabs rate limit or quota reached.") from exc
            raise ElevenLabsUnavailable(f"ElevenLabs streaming synthesis failed with HTTP {status}.") from exc
        except httpx.HTTPError as exc:
            raise ElevenLabsUnavailable("Could not reach ElevenLabs streaming service. Check the backend network connection.") from exc

    def get_info(self) -> dict[str, str | float | bool]:
        return {
            "engine": "ElevenLabs cloud TTS",
            "identity": "N.O.I.R. Obsidian",
            "voice_id": self.voice_id,
            "model": self.model_id,
            "speed": self.speed,
            "mode": "external cloud synthesis",
            "zero_paid_api": False,
            "credential_configured": bool(self.api_key),
        }
