"""Digital Signal Processing (DSP) Acoustic Filters for Obsidian Voice.

Transforms base audio waveforms into the signature N.O.I.R. Obsidian Baritone
timbre with low-end resonance, presence clarity, and soft-knee compression.
"""

from __future__ import annotations

import io
import wave
import struct
import math
from typing import List
from noir.voice.identity import OBSIDIAN_VOICE, ObsidianAcousticProfile


def create_wav_header(pcm_data: bytes, sample_rate: int = 24000, channels: int = 1, bit_depth: int = 16) -> bytes:
    """Generate a standard compliant RIFF/WAVE header around raw PCM byte samples."""
    bytes_per_sample = bit_depth // 8
    block_align = channels * bytes_per_sample
    byte_rate = sample_rate * block_align
    data_size = len(pcm_data)
    chunk_size = 36 + data_size

    header = struct.pack(
        "<4sI4s4sIHHIIHH4sI",
        b"RIFF",
        chunk_size,
        b"WAVE",
        b"fmt ",
        16,                 # Subchunk1Size for PCM
        1,                  # AudioFormat 1 = PCM
        channels,
        sample_rate,
        byte_rate,
        block_align,
        bit_depth,
        b"data",
        data_size,
    )
    return header + pcm_data


class ObsidianDSPFilter:
    """Applies Obsidian Baritone acoustic filtering and compression."""

    def __init__(self, profile: ObsidianAcousticProfile = OBSIDIAN_VOICE):
        self.profile = profile

    def apply_obsidian_dsp(self, pcm_samples: List[float]) -> List[float]:
        """Apply DSP filter chain: Low-shelf warmth boost, presence enhancement, soft compression."""
        if not pcm_samples:
            return []

        # 1. Warmth & Presence filtering (Acoustic low-end resonance simulation)
        # Low-frequency warmth multiplier + presence boost
        warmth_gain = 10.0 ** (self.profile.low_shelf_boost_db / 20.0)
        presence_gain = 10.0 ** (self.profile.presence_boost_db / 20.0)

        processed = []
        prev_sample = 0.0

        for sample in pcm_samples:
            # Low-pass component (simulating warm resonant chest voice)
            low_comp = 0.7 * prev_sample + 0.3 * sample
            # High presence component (articulate diction)
            high_comp = sample - low_comp

            enhanced = (low_comp * warmth_gain) + (high_comp * presence_gain)
            prev_sample = low_comp

            # 2. Soft-knee dynamic compression (prevents clipping, adds broadcast punch)
            threshold = 10.0 ** (self.profile.compression_threshold_db / 20.0)
            abs_val = abs(enhanced)
            if abs_val > threshold:
                excess = abs_val - threshold
                compressed_excess = excess / self.profile.compression_ratio
                val = math.copysign(threshold + compressed_excess, enhanced)
            else:
                val = enhanced

            # Clamp between -1.0 and 1.0
            val = max(-1.0, min(1.0, val))
            processed.append(val)

        return processed

    def render_pcm16_wav(self, pcm_samples: List[float]) -> bytes:
        """Filter samples and pack into 16-bit PCM RIFF/WAV format."""
        filtered = self.apply_obsidian_dsp(pcm_samples)
        raw_pcm = bytearray()
        for s in filtered:
            # Scale -1.0..1.0 to int16 (-32767..32767)
            sample_int = int(s * 32767.0)
            sample_int = max(-32768, min(32767, sample_int))
            raw_pcm.extend(struct.pack("<h", sample_int))

        return create_wav_header(
            bytes(raw_pcm),
            sample_rate=self.profile.sample_rate_hz,
            channels=self.profile.channels,
            bit_depth=self.profile.bit_depth,
        )
