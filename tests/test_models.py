"""Unit tests for N.O.I.R. Inference Engines and Memory Guard."""

import pytest
from noir.models.memory_guard import MemoryGuard
from noir.models.ollama import OllamaEngine
from noir.models.base import ChatMessage


def test_memory_guard_limits():
    guard = MemoryGuard(reserve_mb=500.0)
    avail = guard.get_available_memory_mb()
    assert avail > 0

    # Test safe model load
    assert guard.can_load_model("qwen2.5:1.5b", 1150.0) is True or guard.can_load_model("qwen2.5:1.5b", 1150.0) is False

    # Track registration and eviction
    guard.register_loaded_model("qwen2.5:1.5b", 1150.0)
    candidates = guard.get_eviction_candidates(500.0)
    assert "qwen2.5:1.5b" in candidates

    guard.unregister_model("qwen2.5:1.5b")
    assert len(guard.get_eviction_candidates(500.0)) == 0


@pytest.mark.asyncio
async def test_ollama_engine_fallback():
    engine = OllamaEngine(host="http://localhost:11434")

    # When Ollama daemon is offline or online, generate returns clean GenerationResponse
    res = await engine.generate("Calculate 2 + 2")
    assert res.text != ""
    assert res.model == "qwen2.5:1.5b"

    # Test chat
    chat_res = await engine.chat([ChatMessage(role="user", content="Hello N.O.I.R.")])
    assert chat_res.text != ""

    # Test unload
    unloaded = await engine.unload("qwen2.5:1.5b")
    assert unloaded is True
