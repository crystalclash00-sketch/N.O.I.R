"""Unit and Integration Tests for N.O.I.R. Obsidian Voice Identity & Engines."""

import struct
import pytest
from starlette.testclient import TestClient

from backend.db.database import Database
from backend.auth.manager import AuthManager
from noir.api.app import create_app
from noir.voice.identity import OBSIDIAN_VOICE, ObsidianAcousticProfile
from noir.voice.audio_fx import ObsidianDSPFilter, create_wav_header
from noir.voice.engine import ObsidianVoiceEngine
from noir.voice.stt import OfflineSTTEngine
from noir.voice.pipeline import VoicePipeline


@pytest.fixture
def temp_db(tmp_path):
    db_file = tmp_path / "test_voice.sqlite3"
    db = Database(db_path=db_file)
    db.initialize()
    return db


def test_obsidian_voice_identity_profile():
    assert OBSIDIAN_VOICE.identity_name == "N.O.I.R. Obsidian Voice"
    assert "Baritone" in OBSIDIAN_VOICE.vocal_archetype
    assert OBSIDIAN_VOICE.pitch_semitones < 0.0  # Deepened baritone
    assert OBSIDIAN_VOICE.sample_rate_hz == 24000
    assert OBSIDIAN_VOICE.bit_depth == 16


def test_obsidian_dsp_filter():
    dsp = ObsidianDSPFilter(profile=OBSIDIAN_VOICE)
    # 0.5s of 100 Hz test tone at 24kHz
    samples = [0.5 * (1.0 if (i % 240 < 120) else -1.0) for i in range(12000)]

    filtered = dsp.apply_obsidian_dsp(samples)
    assert len(filtered) == 12000
    # Samples should remain within -1.0 and 1.0 after compression
    assert all(-1.0 <= s <= 1.0 for s in filtered)

    wav_bytes = dsp.render_pcm16_wav(samples)
    assert wav_bytes.startswith(b"RIFF")
    assert b"WAVE" in wav_bytes[:16]
    # Header 44 bytes + 12000 samples * 2 bytes = 24044 bytes
    assert len(wav_bytes) == 44 + (12000 * 2)


def test_obsidian_voice_engine():
    engine = ObsidianVoiceEngine()
    text = "Neural Orchestration, Intelligence & Response"
    wav_bytes = engine.synthesize(text)

    assert wav_bytes.startswith(b"RIFF")
    assert len(wav_bytes) > 1000
    # Verify metadata info
    info = engine.get_info()
    assert info["zero_paid_api"] is True
    assert "Obsidian" in info["engine"]


def test_offline_stt_engine():
    stt = OfflineSTTEngine(sample_rate=16000)

    # 1. Empty payload
    bad_res = stt.transcribe(b"")
    assert bad_res["success"] is False

    # 2. Simulated WAV with voice energy
    pcm = bytearray()
    for i in range(16000):  # 1 second
        val = int(2000 * (1 if i % 100 < 50 else -1))
        pcm.extend(struct.pack("<h", val))
    sim_wav = create_wav_header(bytes(pcm), sample_rate=16000)

    res = stt.transcribe(sim_wav)
    assert res["success"] is True
    assert res["duration_seconds"] == 1.0
    assert res["has_voice_activity"] is True
    assert res["rms_energy"] > 0


def test_voice_pipeline_decoupled():
    pipeline = VoicePipeline()

    # Create 0.5s test tone
    pcm = bytearray()
    for i in range(8000):
        val = int(1500 * (1 if i % 80 < 40 else -1))
        pcm.extend(struct.pack("<h", val))
    sim_wav = create_wav_header(bytes(pcm), sample_rate=16000)

    turn = pipeline.process_voice_turn(sim_wav)
    assert turn["audio_wav_bytes"] > 0
    assert turn["audio_data"].startswith(b"RIFF")
    # Strict compliance with Requirement 13
    assert turn["memory_coupled"] is False


def test_voice_api_endpoints(temp_db):
    auth_mgr = AuthManager(db=temp_db)
    owner = auth_mgr.get_owner()
    raw_key = auth_mgr.create_api_key(
        user_id=owner["user_id"],
        name="Voice Key",
        scopes=["voice:synthesize", "voice:transcribe"],
    )["api_key"]

    app = create_app(db=temp_db)
    client = TestClient(app)
    headers = {"Authorization": f"Bearer {raw_key}"}

    # 1. Voice Identity endpoint
    res_id = client.get("/api/v1/voice/identity", headers=headers)
    assert res_id.status_code == 200
    data = res_id.json()
    assert data["identity"] == "N.O.I.R. Obsidian Voice"
    assert data["zero_paid_api"] is True
    assert data["memory_independent"] is True

    # 2. Synthesize endpoint
    res_synth = client.post(
        "/api/v1/voice/synthesize",
        json={"text": "System operational."},
        headers=headers,
    )
    assert res_synth.status_code == 200
    assert res_synth.headers["content-type"] == "audio/wav"
    assert res_synth.headers["x-voice-identity"] == "N.O.I.R. Obsidian Voice"
    assert res_synth.content.startswith(b"RIFF")

    # 3. Transcribe endpoint
    res_trans = client.post(
        "/api/v1/voice/transcribe",
        content=res_synth.content,
        headers={**headers, "Content-Type": "audio/wav"},
    )
    assert res_trans.status_code == 200
    assert res_trans.json()["success"] is True
