"""Real local Whisper speech recognition for N.O.I.R."""
from __future__ import annotations

import os
import tempfile
from pathlib import Path
from typing import Any


class SpeechRecognitionUnavailable(RuntimeError):
    """Local speech recognition cannot be started."""


class OfflineSTTEngine:
    """Lazy Faster-Whisper transcription with CPU-friendly int8 defaults."""

    def __init__(self, model_name: str | None = None, language: str | None = None,
                 device: str | None = None, compute_type: str | None = None,
                 model: Any | None = None) -> None:
        self.model_name = (model_name or os.getenv("NOIR_WHISPER_MODEL", "base")).strip()
        self.language = (language or os.getenv("NOIR_WHISPER_LANGUAGE", "")).strip() or None
        self.device = (device or os.getenv("NOIR_WHISPER_DEVICE", "cpu")).strip()
        self.compute_type = (compute_type or os.getenv("NOIR_WHISPER_COMPUTE_TYPE", "int8")).strip()
        self._model = model

    def _load_model(self):
        if self._model is not None:
            return self._model
        try:
            from faster_whisper import WhisperModel
        except ImportError as exc:
            raise SpeechRecognitionUnavailable(
                "Local Whisper is not installed. Install N.O.I.R. with the optional "
                "'speech' extra, then allow the selected model to download once."
            ) from exc
        try:
            self._model = WhisperModel(
                self.model_name, device=self.device, compute_type=self.compute_type
            )
        except Exception as exc:
            raise SpeechRecognitionUnavailable(
                f"Could not load the local Whisper '{self.model_name}' model. "
                "Check available memory and complete the model download once."
            ) from exc
        return self._model

    def transcribe(self, audio_bytes: bytes) -> dict[str, Any]:
        if not audio_bytes or len(audio_bytes) < 128:
            return {"success": False, "text": "", "error": "Audio payload is empty or too short to transcribe.", "offline": True}
        if len(audio_bytes) > 25 * 1024 * 1024:
            return {"success": False, "text": "", "error": "Audio payload exceeds the 25 MB limit.", "offline": True}

        model = self._load_model()
        temp_path: str | None = None
        try:
            with tempfile.NamedTemporaryFile(prefix="noir-stt-", suffix=".audio", delete=False) as handle:
                handle.write(audio_bytes)
                temp_path = handle.name
            segments, info = model.transcribe(
                temp_path, language=self.language, beam_size=3,
                vad_filter=True, condition_on_previous_text=False,
            )
            parts = [(getattr(segment, "text", "") or "").strip() for segment in segments]
            transcript = " ".join(part for part in parts if part).strip()
            if not transcript:
                return {
                    "success": False, "text": "",
                    "error": "No speech was recognized. Try speaking closer to the microphone.",
                    "language": getattr(info, "language", None), "offline": True,
                }
            return {
                "success": True, "text": transcript,
                "language": getattr(info, "language", None),
                "language_probability": getattr(info, "language_probability", None),
                "duration_seconds": getattr(info, "duration", None),
                "model": self.model_name, "offline": True,
            }
        except SpeechRecognitionUnavailable:
            raise
        except Exception as exc:
            raise SpeechRecognitionUnavailable(
                "Whisper could not decode this audio. Use WAV, MP3, M4A, or WebM audio and try again."
            ) from exc
        finally:
            if temp_path:
                try:
                    Path(temp_path).unlink(missing_ok=True)
                except OSError:
                    pass
