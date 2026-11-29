"""Health and Diagnostic Routes."""

from __future__ import annotations

from fastapi import APIRouter, Request
from noir.core.version import SYSTEM_NAME, __version__
from noir.core.health import get_system_health
from noir.core.config import NoirConfig
import httpx
import os

router = APIRouter()


@router.get("/health")
async def health_check():
    """Public health and liveness probe."""
    metrics = get_system_health()
    return {
        "status": "healthy",
        "system": SYSTEM_NAME,
        "version": __version__,
        "metrics": metrics,
        "cpu_percent": metrics.get("cpu_percent", 0.0),
        "ram": metrics.get("ram", {}),
        "disk_c": metrics.get("disk_c", {}),
    }



@router.get("/system/diagnostics")
async def system_diagnostics(request: Request):
    """Report backend, local model, provider, and voice readiness without secrets."""
    user_id = getattr(request.state, "user_id", "anonymous")
    config = NoirConfig.load()
    ollama_url = config.engine.host.rstrip("/")
    ollama_status = {"reachable": False, "url": ollama_url, "model": config.engine.default_model}
    try:
        async with httpx.AsyncClient(timeout=httpx.Timeout(2.5, connect=1.0)) as client:
            response = await client.get(f"{ollama_url}/api/tags")
            response.raise_for_status()
            payload = response.json()
            available = [
                item.get("name", "")
                for item in payload.get("models", [])
                if isinstance(item, dict)
            ]
            ollama_status["reachable"] = True
            ollama_status["available_models"] = available
            ollama_status["configured_model_present"] = any(
                name == config.engine.default_model
                or name.startswith(config.engine.default_model + ":")
                for name in available
            )
    except Exception as exc:
        ollama_status["error"] = type(exc).__name__

    from noir.voice.elevenlabs import ElevenLabsVoiceEngine
    elevenlabs = ElevenLabsVoiceEngine()
    return {
        "backend": {"status": "healthy", "version": __version__, "authenticated_as": user_id},
        "local_inference": ollama_status,
        "voice": {
            "preferred_engine": "elevenlabs",
            "elevenlabs_configured": bool(elevenlabs.api_key),
            "elevenlabs_voice_id": elevenlabs.voice_id,
            "elevenlabs_model": elevenlabs.model_id,
            "local_kokoro_available": True,
        },
        "provider_credentials": {
            "openai": bool(os.getenv("OPENAI_API_KEY")),
            "gemini": bool(os.getenv("GEMINI_API_KEY")),
            "claude": bool(os.getenv("ANTHROPIC_API_KEY")),
            "grok": bool(os.getenv("XAI_API_KEY")),
            "deepseek": bool(os.getenv("DEEPSEEK_API_KEY")),
        },
    }


@router.get("/system/info")
async def system_info(request: Request):
    """Detailed authenticated system diagnostic info."""
    user_id = getattr(request.state, "user_id", "anonymous")
    metrics = get_system_health()
    return {
        "system": SYSTEM_NAME,
        "version": __version__,
        "authenticated_as": user_id,
        "telemetry": metrics,
    }
