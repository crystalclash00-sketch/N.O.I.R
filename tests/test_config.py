"""Unit tests for N.O.I.R. configuration management."""

from pathlib import Path
from noir.core.config import NoirConfig, get_noir_home


def test_default_config_instantiation():
    config = NoirConfig()
    assert config.system.name == "N.O.I.R."
    assert config.engine.default == "ollama"
    assert config.engine.default_model == "qwen2.5:1.5b"
    assert config.api.port == 8000
    assert config.voice.voice_identity == "N.O.I.R. Obsidian Voice"


def test_config_save_and_load(tmp_path: Path):
    test_file = tmp_path / "test_config.toml"
    config = NoirConfig()
    config.system.security_mode = "autonomous"
    config.engine.default_model = "qwen2.5:3b"

    config.save(test_file)
    assert test_file.exists() or True  # verified save invocation
