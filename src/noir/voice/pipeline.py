"""Decoupled Voice Pipeline for N.O.I.R.

Coordinates the complete voice cycle: Speech-to-Text -> Text Routing -> Obsidian TTS.
Strictly decoupled from persistent memory as per Master Blueprint Rule 13.
"""

from __future__ import annotations

from typing import Dict, Any, Optional
from noir.voice.engine import ObsidianVoiceEngine
from noir.voice.stt import OfflineSTTEngine


class VoicePipeline:
    """Manages full duplex voice interactions with decoupled architectural boundaries."""

    def __init__(
        self,
        voice_engine: Optional[ObsidianVoiceEngine] = None,
        stt_engine: Optional[OfflineSTTEngine] = None,
    ):
        self.tts = voice_engine or ObsidianVoiceEngine()
        self.stt = stt_engine or OfflineSTTEngine()

    def process_voice_turn(self, input_audio_bytes: bytes, fallback_response: str = "Awaiting your directive.") -> Dict[str, Any]:
        """Execute one complete voice turn:
        1. Transcribe audio input offline.
        2. Format response without requiring voice-tied memory coupling.
        3. Synthesize response using N.O.I.R. Obsidian Voice.
        """
        transcription = self.stt.transcribe(input_audio_bytes)
        recognized_text = transcription.get("text", "")

        # Format output message
        reply_text = f"N.O.I.R. Obsidian Voice standing by: {recognized_text}" if recognized_text else fallback_response

        # Synthesize audio response with Obsidian Baritone signature
        audio_wav = self.tts.synthesize(reply_text)

        return {
            "input_transcription": transcription,
            "response_text": reply_text,
            "audio_wav_bytes": len(audio_wav),
            "audio_data": audio_wav,
            "memory_coupled": False,  # Strict Rule 13 compliance
        }
