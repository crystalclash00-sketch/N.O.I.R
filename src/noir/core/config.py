"""N.O.I.R. system configuration management with zero-dependency fallback."""

from __future__ import annotations

import os
from pathlib import Path
from typing import Any, Dict, List, Optional
from dataclasses import dataclass, field, asdict

try:
    from pydantic import BaseModel, Field

    HAS_PYDANTIC = True
except ImportError:
    HAS_PYDANTIC = False


def get_noir_home() -> Path:
    """Return the base path for N.O.I.R. user data (~/.noir)."""
    override = os.environ.get("NOIR_HOME")
    if override:
        path = Path(override).expanduser().resolve()
    else:
        path = Path.home() / ".noir"
    path.mkdir(parents=True, exist_ok=True)
    return path


def get_config_file() -> Path:
    """Return the path to the configuration file (~/.noir/config.toml)."""
    return get_noir_home() / "config.toml"


@dataclass
class SystemSettings:
    name: str = "N.O.I.R."
    environment: str = "development"
    data_dir: str = ""
    log_level: str = "INFO"
    security_mode: str = "supervised"  # advisory, supervised, autonomous

    def __post_init__(self):
        if not self.data_dir:
            self.data_dir = str(get_noir_home() / "data")


@dataclass
class EngineSettings:
    default: str = "ollama"
    host: str = "http://localhost:11434"
    default_model: str = "qwen2.5:1.5b"
    fallback_model: str = "qwen2.5:3b"
    request_timeout_seconds: int = 60
    max_tokens: int = 2048
    temperature: float = 0.7


@dataclass
class APISettings:
    host: str = "127.0.0.1"
    port: int = 8000
    enable_auth: bool = True
    base_url: str = "http://127.0.0.1:8000"
    cors_origins: List[str] = field(default_factory=lambda: [
        "http://localhost:5173",
        "http://localhost:1420",
        "http://localhost:8000",
        "tauri://localhost",
        "http://tauri.localhost",
        "capacitor://localhost",
        "https://localhost",
    ])


@dataclass
class MemorySettings:
    storage: str = "sqlite"
    db_name: str = "memory.sqlite3"
    vector_dimension: int = 384
    max_facts: int = 5000
    prune_threshold: int = 4500


@dataclass
class VoiceSettings:
    enabled: bool = False
    voice_identity: str = "N.O.I.R. Obsidian Voice"
    stt_engine: str = "faster-whisper"
    stt_model_size: str = "small"
    stt_device: str = "cpu"
    tts_engine: str = "kokoro"
    tts_voice_id: str = "obsidian_baritone"
    bengali_tts_engine: str = "piper"
    bengali_voice_id: str = "bn_BD-default"
    vad_threshold: float = 0.85
    wake_word: str = "noir"


@dataclass
class SwarmSettings:
    max_concurrent_workers: int = 2
    default_priority: int = 5
    job_timeout_seconds: int = 300
    enable_checkpointing: bool = True


@dataclass
class NoirConfig:
    system: SystemSettings = field(default_factory=SystemSettings)
    engine: EngineSettings = field(default_factory=EngineSettings)
    api: APISettings = field(default_factory=APISettings)
    memory: MemorySettings = field(default_factory=MemorySettings)
    voice: VoiceSettings = field(default_factory=VoiceSettings)
    swarm: SwarmSettings = field(default_factory=SwarmSettings)

    @classmethod
    def load(cls, path: Optional[Path] = None) -> "NoirConfig":
        """Load configuration from disk, creating default if missing."""
        config_path = path or get_config_file()
        if not config_path.exists():
            instance = cls()
            instance.save(config_path)
            return instance

        try:
            import tomllib
            import dataclasses
            with open(config_path, "rb") as f:
                data = tomllib.load(f)

            def _filter_dataclass(target_cls, d: Dict[str, Any]) -> Dict[str, Any]:
                valid_fields = {f.name for f in dataclasses.fields(target_cls)}
                return {k: v for k, v in d.items() if k in valid_fields}
            
            return cls(
                system=SystemSettings(**_filter_dataclass(SystemSettings, data.get("system", {}))),
                engine=EngineSettings(**_filter_dataclass(EngineSettings, data.get("engine", {}))),
                api=APISettings(**_filter_dataclass(APISettings, data.get("api", {}))),
                memory=MemorySettings(**_filter_dataclass(MemorySettings, data.get("memory", {}))),
                voice=VoiceSettings(**_filter_dataclass(VoiceSettings, data.get("voice", {}))),
                swarm=SwarmSettings(**_filter_dataclass(SwarmSettings, data.get("swarm", {}))),
            )
        except Exception:
            return cls()

    def to_dict(self) -> Dict[str, Any]:
        """Convert configuration to dictionary."""
        return asdict(self)

    def save(self, path: Optional[Path] = None) -> None:
        """Serialize configuration to TOML format."""
        config_path = path or get_config_file()
        config_path.parent.mkdir(parents=True, exist_ok=True)
        try:
            import tomli_w
            with open(config_path, "wb") as f:
                tomli_w.dump(self.to_dict(), f)
        except ImportError:
            # Fallback simple TOML writer
            content = [
                "[system]",
                f'name = "{self.system.name}"',
                f'environment = "{self.system.environment}"',
                f'data_dir = "{self.system.data_dir}"',
                f'log_level = "{self.system.log_level}"',
                f'security_mode = "{self.system.security_mode}"',
                "",
                "[engine]",
                f'default = "{self.engine.default}"',
                f'host = "{self.engine.host}"',
                f'default_model = "{self.engine.default_model}"',
                f'fallback_model = "{self.engine.fallback_model}"',
                "",
                "[api]",
                f'host = "{self.api.host}"',
                f"port = {self.api.port}",
                f'base_url = "{self.api.base_url}"',
                "",
                "[voice]",
                f'voice_identity = "{self.voice.voice_identity}"',
                f'stt_engine = "{self.voice.stt_engine}"',
                f'tts_engine = "{self.voice.tts_engine}"',
            ]
            config_path.write_text("\n".join(content), encoding="utf-8")
