"""Local neural speech synthesis for N.O.I.R.

Uses Kokoro ONNX (MIT runtime; Apache-2.0 model) instead of tone generation.
Model assets are downloaded once, SHA-256 checked, and then run locally.
No JARVIS/AGPL source is copied into this module.
"""
from __future__ import annotations

import hashlib
import io
import os
import struct
import threading
import urllib.request
from functools import lru_cache
import wave
from pathlib import Path
from typing import Any

MODEL_URL = "https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.1/kokoro-v1.0.int8.onnx"
VOICES_URL = "https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.1/voices-v1.0.bin"
MODEL_SHA256 = "ae315a79b623f244700e4afb9246c46a26066782e049ba174bf3ba433970ee9c"
VOICES_SHA256 = "bca610b8308e8d99f32e6fe4197e7ec01679264efed0cac9140fe9c29f1fbf7d"
DEFAULT_VOICE = "am_onyx"
VOICE_CHOICES = ("am_onyx", "am_michael", "bm_george")
DEFAULT_SPEED = 0.94
SAMPLE_RATE = 24000
_DOWNLOAD_LOCK = threading.Lock()


class VoiceModelUnavailable(RuntimeError):
    """Raised when the optional runtime or verified voice model is not ready."""


def _model_dir() -> Path:
    configured = os.getenv("NOIR_TTS_MODEL_DIR")
    if configured:
        return Path(configured).expanduser()
    root = os.getenv("LOCALAPPDATA")
    return (Path(root) / "N.O.I.R" / "models" / "kokoro") if root else (Path.home() / ".noir" / "models" / "kokoro")


def _sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _download_verified(url: str, destination: Path, expected_sha: str) -> None:
    if destination.is_file() and _sha256(destination) == expected_sha:
        return
    destination.parent.mkdir(parents=True, exist_ok=True)
    partial = destination.with_suffix(destination.suffix + ".part")
    try:
        request = urllib.request.Request(url, headers={"User-Agent": "NOIR-Voice/1.0"})
        with urllib.request.urlopen(request, timeout=90) as response, partial.open("wb") as output:
            while True:
                chunk = response.read(1024 * 1024)
                if not chunk:
                    break
                output.write(chunk)
        actual = _sha256(partial)
        if actual != expected_sha:
            raise VoiceModelUnavailable(f"Voice model checksum mismatch for {destination.name}.")
        partial.replace(destination)
    except Exception as exc:
        try:
            partial.unlink(missing_ok=True)
        except OSError:
            pass
        if isinstance(exc, VoiceModelUnavailable):
            raise
        raise VoiceModelUnavailable(f"Could not download {destination.name}: {exc}") from exc


class ObsidianVoiceEngine:
    """Natural local neural voice with a warm, composed baritone presentation."""

    def __init__(self, voice: str = DEFAULT_VOICE, speed: float = DEFAULT_SPEED, kokoro: Any = None):
        if voice not in VOICE_CHOICES:
            raise ValueError(f"Unsupported N.O.I.R. voice. Choose one of: {', '.join(VOICE_CHOICES)}")
        if not 0.80 <= float(speed) <= 1.20:
            raise ValueError("Voice speed must be between 0.80 and 1.20.")
        self.voice = voice
        self.speed = float(speed)
        self._kokoro = kokoro

    @staticmethod
    def _assets() -> tuple[Path, Path]:
        root = _model_dir()
        model = root / "kokoro-v1.0.int8.onnx"
        voices = root / "voices-v1.0.bin"
        with _DOWNLOAD_LOCK:
            _download_verified(MODEL_URL, model, MODEL_SHA256)
            _download_verified(VOICES_URL, voices, VOICES_SHA256)
        return model, voices

    def _runtime(self):
        if self._kokoro is not None:
            return self._kokoro
        try:
            from kokoro_onnx import Kokoro
        except ImportError as exc:
            raise VoiceModelUnavailable(
                "The local neural voice runtime is not installed. Reinstall N.O.I.R. with its standard project dependencies."
            ) from exc
        model, voices = self._assets()
        try:
            self._kokoro = Kokoro(str(model), str(voices))
        except Exception as exc:
            raise VoiceModelUnavailable(f"Could not initialize the local voice model: {exc}") from exc
        return self._kokoro

    def synthesize(self, text: str) -> bytes:
        clean = " ".join(str(text).split())
        if not clean:
            raise ValueError("Text to speak cannot be empty.")
        if len(clean) > 6000:
            raise ValueError("Text is too long for one voice response (maximum 6000 characters).")
        # Kokoro v1.0's default model is an English voice model. Do not silently
        # pretend it can pronounce Bengali; the client can use a device voice fallback.
        if any("\u0980" <= char <= "\u09ff" for char in clean):
            raise VoiceModelUnavailable("Bengali script is not supported by this voice model yet. Use the device's Bengali voice for this reply.")
        try:
            samples, sample_rate = self._runtime().create(
                clean, voice=self.voice, speed=self.speed, lang="en-us"
            )
        except VoiceModelUnavailable:
            raise
        except Exception as exc:
            raise VoiceModelUnavailable(f"Neural speech generation failed: {exc}") from exc

        # Keep the model's natural timbre. Only apply a gentle peak limiter; do not
        # pitch-shift the voice (which makes speech sound artificial).
        pcm = bytearray()
        for sample in samples:
            value = float(sample)
            value = max(-1.0, min(1.0, value))
            value = int(value * 32767.0)
            pcm.extend(struct.pack("<h", max(-32768, min(32767, value))))
        if not pcm:
            raise VoiceModelUnavailable("The voice model returned an empty audio stream.")
        output = io.BytesIO()
        with wave.open(output, "wb") as wav:
            wav.setnchannels(1)
            wav.setsampwidth(2)
            wav.setframerate(int(sample_rate or SAMPLE_RATE))
            wav.writeframes(bytes(pcm))
        return output.getvalue()

    def get_info(self) -> dict[str, Any]:
        root = _model_dir()
        ready = (root / "kokoro-v1.0.int8.onnx").is_file() and (root / "voices-v1.0.bin").is_file()
        try:
            import kokoro_onnx  # noqa: F401
            runtime_installed = True
        except ImportError:
            runtime_installed = False
        return {
            "engine": "Kokoro ONNX Neural TTS",
            "identity": "N.O.I.R. Obsidian",
            "voice": self.voice,
            "voice_style": "warm, low-register, measured, clear",
            "speed": self.speed,
            "sample_rate_hz": SAMPLE_RATE,
            "mode": "local neural synthesis",
            "zero_paid_api": True,
            "runtime_installed": runtime_installed,
            "model_ready": ready,
            "model_directory": str(root),
            "supported_language": "English (US)",
            "bengali_fallback": "device speech voice",
        }


@lru_cache(maxsize=4)
def get_voice_engine(voice: str = DEFAULT_VOICE, speed: float = DEFAULT_SPEED) -> ObsidianVoiceEngine:
    """Reuse the loaded ONNX model between requests instead of reloading it for every reply."""
    return ObsidianVoiceEngine(voice=voice, speed=speed)
