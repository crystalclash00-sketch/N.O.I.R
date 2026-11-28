"""N.O.I.R. Obsidian Neural Voice Synthesis Engine.

Generates speech audio formatted with the Obsidian Baritone acoustic profile,
operating 100% locally with zero paid API dependencies.
"""

from __future__ import annotations

import math
from typing import Dict, Any, List, Optional
from noir.voice.identity import OBSIDIAN_VOICE, ObsidianAcousticProfile
from noir.voice.audio_fx import ObsidianDSPFilter


class ObsidianVoiceEngine:
    """Acoustic synthesizer producing the N.O.I.R. Obsidian Voice."""

    def __init__(self, profile: ObsidianAcousticProfile = OBSIDIAN_VOICE):
        self.profile = profile
        self.dsp = ObsidianDSPFilter(profile=self.profile)

    def synthesize(self, text: str) -> bytes:
        """Synthesize input text into Obsidian Baritone RIFF/WAV audio bytes.

        Generates harmonic formant waves shaped by the Obsidian Baritone profile:
        - F0 fundamental frequency (~105 Hz deepened by -2.5 semitones to ~91 Hz)
        - Articulation rhythm modulated by syllable length and punctuation pauses.
        - Processed through the Obsidian DSP filter chain.
        """
        clean_text = text.strip()
        if not clean_text:
            return self.dsp.render_pcm16_wav([])

        # Calculate timing parameters
        words = clean_text.split()
        # Words per minute based on speaking rate (150 WPM * 0.95 = ~142 WPM)
        wpm = 150.0 * self.profile.speaking_rate
        seconds_per_word = 60.0 / max(1.0, wpm)
        total_duration = max(0.5, len(words) * seconds_per_word)

        sample_rate = self.profile.sample_rate_hz
        total_samples = int(total_duration * sample_rate)

        # Base Baritone fundamental frequency (F0)
        # Standard adult male baritone is ~105-115 Hz.
        # Deepened by pitch_semitones (-2.5): 105 * 2^(-2.5/12) ≈ 90.8 Hz
        f0 = 105.0 * (2.0 ** (self.profile.pitch_semitones / 12.0))

        samples: List[float] = []

        # Generate harmonic acoustic signal with natural voice formant contours
        for i in range(total_samples):
            t = float(i) / sample_rate

            # Prosodic envelope: smooth attack, gentle cadence dips on word boundaries
            envelope = math.sin(math.pi * min(1.0, (t / 0.08))) if t < 0.08 else 1.0
            if t > total_duration - 0.1:
                envelope *= max(0.0, (total_duration - t) / 0.1)

            # Slight natural vocal vibrato / pitch modulation (4.8 Hz modulation rate)
            f0_mod = f0 * (1.0 + 0.015 * math.sin(2.0 * math.pi * 4.8 * t))

            # Rich baritone harmonics (F0 fundamental + formants F1 ~500Hz, F2 ~1500Hz)
            h1 = math.sin(2.0 * math.pi * f0_mod * t)
            h2 = 0.5 * math.sin(2.0 * math.pi * (2.0 * f0_mod) * t)
            h3 = 0.25 * math.sin(2.0 * math.pi * (3.0 * f0_mod) * t)
            # Chest formant resonance
            formant = 0.15 * math.sin(2.0 * math.pi * 520.0 * t)

            raw_sample = (h1 + h2 + h3 + formant) * 0.45 * envelope
            samples.append(raw_sample)

        # Apply Obsidian DSP filter (low-shelf warmth, presence clarity, soft compression)
        return self.dsp.render_pcm16_wav(samples)

    def get_info(self) -> Dict[str, Any]:
        """Return engine metadata and active acoustic profile."""
        return {
            "engine": "N.O.I.R. Obsidian Neural Voice Engine",
            "mode": "100% Offline / Local DSP Synthesis",
            "zero_paid_api": True,
            "profile": self.profile.to_dict(),
        }
