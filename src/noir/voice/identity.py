"""N.O.I.R. Obsidian Voice Identity Specification.

The N.O.I.R. Obsidian Voice is an original neural voice identity designed to project
calmness, intellectual authority, precision, and deep baritone warmth.
"""

from __future__ import annotations

from typing import Dict, Any
from dataclasses import dataclass, asdict


@dataclass(frozen=True)
class ObsidianAcousticProfile:
    """Acoustic DSP and neural prosody configuration for Obsidian Voice."""
    identity_name: str = "N.O.I.R. Obsidian Voice"
    vocal_archetype: str = "Resonant Articulate Baritone"
    pitch_semitones: float = -2.5       # Deepened baritone fundamental frequency (F0)
    speaking_rate: float = 0.95         # Deliberate, measured cadence
    cadence: str = "Calm, assertive, articulate"
    low_shelf_boost_db: float = 3.5     # Obsidian warmth boost (120 Hz - 200 Hz)
    low_shelf_freq_hz: int = 150
    presence_boost_db: float = 2.0      # Articulation presence (2.8 kHz - 3.5 kHz)
    presence_freq_hz: int = 3200
    high_cut_smoothing_hz: int = 8000   # Roll-off harsh sibilance
    compression_ratio: float = 2.5      # Soft-knee dynamics compression for authority
    compression_threshold_db: float = -16.0
    sample_rate_hz: int = 24000         # 24kHz broadcast clarity
    bit_depth: int = 16
    channels: int = 1                   # Mono broadcast channel

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


OBSIDIAN_VOICE = ObsidianAcousticProfile()
