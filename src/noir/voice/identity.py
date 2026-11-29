"""N.O.I.R. Obsidian voice identity and presentation defaults.

The voice is an original product identity, not a clone of a real person's voice.
"""
from __future__ import annotations

from dataclasses import dataclass, asdict
from typing import Any


@dataclass(frozen=True)
class ObsidianAcousticProfile:
    identity_name: str = "N.O.I.R. Obsidian"
    vocal_archetype: str = "Warm low-register neural voice"
    default_voice: str = "am_onyx"
    available_voices: tuple[str, ...] = ("am_onyx", "am_michael", "bm_george")
    speaking_rate: float = 0.94
    cadence: str = "Calm, measured, articulate"
    sample_rate_hz: int = 24000
    bit_depth: int = 16
    channels: int = 1

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


OBSIDIAN_VOICE = ObsidianAcousticProfile()
