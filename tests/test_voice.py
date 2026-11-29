"""Tests for N.O.I.R. voice identity and neural TTS adapter."""
import io
import wave
import pytest

from noir.voice.identity import OBSIDIAN_VOICE
from noir.voice.engine import ObsidianVoiceEngine, VoiceModelUnavailable


class FakeKokoro:
    def create(self, text, voice, speed, lang):
        assert text == "System operational."
        assert voice == "am_onyx"
        assert speed == 0.94
        assert lang == "en-us"
        return [0.0, 0.2, -0.2, 0.1] * 100, 24000


def test_obsidian_voice_identity_profile():
    assert OBSIDIAN_VOICE.identity_name == "N.O.I.R. Obsidian"
    assert "low-register" in OBSIDIAN_VOICE.vocal_archetype
    assert OBSIDIAN_VOICE.sample_rate_hz == 24000
    assert OBSIDIAN_VOICE.bit_depth == 16


def test_neural_tts_adapter_outputs_valid_wav():
    engine = ObsidianVoiceEngine(kokoro=FakeKokoro())
    audio = engine.synthesize("System operational.")
    assert audio.startswith(b"RIFF")
    with wave.open(io.BytesIO(audio), "rb") as wav:
        assert wav.getnchannels() == 1
        assert wav.getframerate() == 24000
        assert wav.getsampwidth() == 2
        assert wav.getnframes() == 400


def test_voice_rejects_unsupported_voice_and_speed():
    with pytest.raises(ValueError):
        ObsidianVoiceEngine(voice="unknown")
    with pytest.raises(ValueError):
        ObsidianVoiceEngine(speed=1.5)


def test_bengali_uses_explicit_fallback_instead_of_fake_pronunciation():
    engine = ObsidianVoiceEngine(kokoro=FakeKokoro())
    with pytest.raises(VoiceModelUnavailable, match="Bengali script"):
        engine.synthesize("বাংলায় কথা বলো")


def test_empty_and_oversized_text_are_rejected():
    engine = ObsidianVoiceEngine(kokoro=FakeKokoro())
    with pytest.raises(ValueError):
        engine.synthesize("   ")
    with pytest.raises(ValueError):
        engine.synthesize("x" * 6001)
