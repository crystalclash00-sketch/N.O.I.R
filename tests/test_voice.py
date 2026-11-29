"""Tests for N.O.I.R. voice identity and neural TTS adapter."""
import io
import wave
import pytest
import numpy as np

from noir.voice.identity import OBSIDIAN_VOICE
from noir.voice.engine import ObsidianVoiceEngine, VoiceModelUnavailable
from noir.voice.fish_audio import FishAudioVoiceEngine, FishAudioUnavailable
import httpx


class FakeKokoro:
    def get_voice_style(self, voice):
        assert voice in {"am_michael", "bm_george"}
        return np.array([1.0, 0.0]) if voice == "am_michael" else np.array([0.0, 1.0])

    def create(self, text, voice, speed, lang, **kwargs):
        assert text == "System operational."
        assert voice == "am_onyx"
        assert speed == 0.92
        assert lang == "en-us"
        assert kwargs["continuous"] is True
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



def test_fish_audio_tts_uses_authorized_configured_voice(monkeypatch):
    monkeypatch.setenv("FISH_API_KEY", "test-key")
    monkeypatch.setenv("FISH_AUDIO_VOICE_ID", "voice-model-123")
    def handler(request):
        assert request.url.path == "/v1/tts"
        assert request.headers["Authorization"] == "Bearer test-key"
        assert request.headers["model"] == "s2.1-pro-free"
        payload = __import__("json").loads(request.content)
        assert payload["reference_id"] == "voice-model-123"
        assert payload["text"] == "Hello N.O.I.R."
        return httpx.Response(200, content=b"fake-mp3")
    client = httpx.Client(transport=httpx.MockTransport(handler))
    audio = FishAudioVoiceEngine(client=client).synthesize(" Hello   N.O.I.R. ")
    assert audio == b"fake-mp3"


def test_fish_audio_requires_key_and_voice_id(monkeypatch):
    monkeypatch.delenv("FISH_API_KEY", raising=False)
    monkeypatch.delenv("FISH_AUDIO_VOICE_ID", raising=False)
    with pytest.raises(FishAudioUnavailable, match="FISH_API_KEY"):
        FishAudioVoiceEngine().synthesize("Hello")
    monkeypatch.setenv("FISH_API_KEY", "test-key")
    with pytest.raises(FishAudioUnavailable, match="FISH_AUDIO_VOICE_ID"):
        FishAudioVoiceEngine().synthesize("Hello")


def test_fish_audio_rejects_invalid_text_and_speed(monkeypatch):
    monkeypatch.setenv("FISH_API_KEY", "test-key")
    monkeypatch.setenv("FISH_AUDIO_VOICE_ID", "voice-model-123")
    with pytest.raises(ValueError):
        FishAudioVoiceEngine(speed=1.5)
    with pytest.raises(ValueError):
        FishAudioVoiceEngine().synthesize("   ")


def test_offline_stt_uses_real_model_and_returns_transcript():
    from types import SimpleNamespace
    from noir.voice.stt import OfflineSTTEngine

    class FakeWhisper:
        def transcribe(self, path, **kwargs):
            assert __import__("pathlib").Path(path).read_bytes() == b"x" * 256
            assert kwargs["vad_filter"] is True
            return iter([
                SimpleNamespace(text=" Hello"),
                SimpleNamespace(text="N.O.I.R."),
            ]), SimpleNamespace(language="en", language_probability=0.99, duration=1.4)

    result = OfflineSTTEngine(model=FakeWhisper()).transcribe(b"x" * 256)
    assert result["success"] is True
    assert result["text"] == "Hello N.O.I.R."
    assert result["language"] == "en"
    assert result["offline"] is True


def test_offline_stt_rejects_empty_and_oversized_audio():
    from noir.voice.stt import OfflineSTTEngine
    engine = OfflineSTTEngine(model=object())
    assert engine.transcribe(b"")["success"] is False
    assert "25 MB" in engine.transcribe(b"x" * (25 * 1024 * 1024 + 1))["error"]


def test_offline_stt_reports_missing_optional_dependency(monkeypatch):
    import builtins
    from noir.voice.stt import OfflineSTTEngine, SpeechRecognitionUnavailable

    original_import = builtins.__import__
    def blocked(name, *args, **kwargs):
        if name == "faster_whisper":
            raise ImportError("not installed")
        return original_import(name, *args, **kwargs)
    monkeypatch.setattr(builtins, "__import__", blocked)
    with pytest.raises(SpeechRecognitionUnavailable, match="optional 'speech' extra"):
        OfflineSTTEngine()._load_model()


@pytest.mark.asyncio
async def test_elevenlabs_stream_yields_audio_chunks_and_uses_flash_model(monkeypatch):
    from noir.voice.elevenlabs import ElevenLabsVoiceEngine

    monkeypatch.setenv("ELEVENLABS_API_KEY", "test-key")
    monkeypatch.delenv("ELEVENLABS_VOICE_ID", raising=False)
    monkeypatch.delenv("ELEVENLABS_MODEL", raising=False)

    class FakeResponse:
        async def __aenter__(self):
            return self

        async def __aexit__(self, *args):
            return None

        def raise_for_status(self):
            return None

        async def aiter_bytes(self):
            yield b"mp3-first"
            yield b"mp3-second"

    class FakeAsyncClient:
        def __init__(self, **kwargs):
            pass

        async def __aenter__(self):
            return self

        async def __aexit__(self, *args):
            return None

        def stream(self, method, url, **kwargs):
            assert method == "POST"
            assert url.endswith("/text-to-speech/6WwXjDDEMyNmFG95zycZ/stream")
            assert kwargs["headers"]["xi-api-key"] == "test-key"
            assert kwargs["json"]["model_id"] == "eleven_flash_v2_5"
            assert kwargs["json"]["text"] == "Hello N.O.I.R."
            return FakeResponse()

    monkeypatch.setattr("noir.voice.elevenlabs.httpx.AsyncClient", FakeAsyncClient)
    engine = ElevenLabsVoiceEngine()
    chunks = [chunk async for chunk in engine.stream(" Hello   N.O.I.R. ")]
    assert chunks == [b"mp3-first", b"mp3-second"]
    assert engine.voice_id == "6WwXjDDEMyNmFG95zycZ"
    assert engine.model_id == "eleven_flash_v2_5"
