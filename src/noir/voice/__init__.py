"""N.O.I.R. Original Neural Voice Package."""

from noir.voice.identity import OBSIDIAN_VOICE, ObsidianAcousticProfile
from noir.voice.audio_fx import ObsidianDSPFilter
from noir.voice.engine import ObsidianVoiceEngine
from noir.voice.stt import OfflineSTTEngine
from noir.voice.pipeline import VoicePipeline

__all__ = [
    "OBSIDIAN_VOICE",
    "ObsidianAcousticProfile",
    "ObsidianDSPFilter",
    "ObsidianVoiceEngine",
    "OfflineSTTEngine",
    "VoicePipeline",
]
