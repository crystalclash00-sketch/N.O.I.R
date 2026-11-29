"""Ollama and local llama.cpp client for N.O.I.R. Tier 1 Offline Core."""

from __future__ import annotations

import json
import httpx
from typing import AsyncIterator, List, Optional

from noir.models.base import BaseInferenceEngine, GenerationResponse, ChatMessage
from noir.models.memory_guard import MemoryGuard


# Standard Quantized Model Profiles (GGUF Q4_K_M)
MODEL_MEMORY_PROFILES = {
    "qwen2.5:1.5b": 1150.0,  # ~1.15 GB RAM
    "qwen2.5:3b": 2250.0,    # ~2.25 GB RAM
    "qwen2.5:0.5b": 550.0,   # ~550 MB RAM
}


class OllamaEngine(BaseInferenceEngine):
    """Local inference engine connecting to Ollama/llama.cpp server."""

    def __init__(
        self,
        host: str = "http://localhost:11434",
        default_model: str = "qwen2.5:1.5b",
        memory_guard: Optional[MemoryGuard] = None,
    ):
        self.host = host.rstrip("/")
        self.default_model = default_model
        self.memory_guard = memory_guard or MemoryGuard()
        self._client = httpx.AsyncClient(base_url=self.host, timeout=60.0)

    async def is_available(self) -> bool:
        """Check if local Ollama daemon is running."""
        try:
            res = await self._client.get("/api/tags")
            return res.status_code == 200
        except Exception:
            return False

    async def generate(
        self,
        prompt: str,
        model: Optional[str] = None,
        max_tokens: int = 2048,
        temperature: float = 0.7,
        stream: bool = False,
    ) -> GenerationResponse | AsyncIterator[str]:
        target_model = model or self.default_model
        required_ram = MODEL_MEMORY_PROFILES.get(target_model, 1200.0)

        # Check memory guard
        if not self.memory_guard.can_load_model(target_model, required_ram):
            # Gracefully handle memory pressure
            evict = self.memory_guard.get_eviction_candidates(required_ram)
            for m in evict:
                await self.unload(m)

        payload = {
            "model": target_model,
            "prompt": prompt,
            "stream": stream,
            "options": {
                "num_predict": max_tokens,
                "temperature": temperature,
            },
        }

        try:
            if stream:
                return self._stream_generate(payload)

            res = await self._client.post("/api/generate", json=payload)
            res.raise_for_status()
            data = res.json()
            self.memory_guard.register_loaded_model(target_model, required_ram)
            answer = data.get("response", "")
            if not isinstance(answer, str) or not answer.strip():
                raise RuntimeError("Ollama returned an empty response.")
            return GenerationResponse(
                text=answer,
                model=target_model,
                tokens_generated=data.get("eval_count", 0),
                finish_reason="stop",
            )
        except httpx.HTTPStatusError as exc:
            raise RuntimeError(
                f"Ollama returned HTTP {exc.response.status_code}. Confirm that the model '{target_model}' is installed."
            ) from exc
        except httpx.RequestError as exc:
            raise RuntimeError(
                f"Cannot reach Ollama at {self.host}. Start Ollama and confirm that '{target_model}' is installed."
            ) from exc

    async def _stream_generate(self, payload: dict) -> AsyncIterator[str]:
        """Stream actual Ollama token chunks; surface failures instead of faking output."""
        try:
            async with self._client.stream("POST", "/api/generate", json=payload) as response:
                response.raise_for_status()
                async for line in response.aiter_lines():
                    if not line:
                        continue
                    try:
                        data = json.loads(line)
                    except json.JSONDecodeError as exc:
                        raise RuntimeError("Ollama returned an invalid streaming frame.") from exc
                    chunk = data.get("response", "")
                    if chunk:
                        yield chunk
                    if data.get("error"):
                        raise RuntimeError(str(data["error"]))
        except httpx.HTTPStatusError as exc:
            raise RuntimeError(f"Ollama returned HTTP {exc.response.status_code}.") from exc
        except httpx.RequestError as exc:
            raise RuntimeError(f"Cannot reach the local Ollama service at {self.host}: {exc}") from exc

    async def chat(
        self,
        messages: List[ChatMessage],
        model: Optional[str] = None,
        max_tokens: int = 2048,
        temperature: float = 0.7,
        stream: bool = False,
    ) -> GenerationResponse | AsyncIterator[str]:
        target_model = model or self.default_model
        payload_messages = [{"role": m.role, "content": m.content} for m in messages]

        payload = {
            "model": target_model,
            "messages": payload_messages,
            "stream": stream,
            "options": {
                "num_predict": max_tokens,
                "temperature": temperature,
            },
        }

        try:
            res = await self._client.post("/api/chat", json=payload)
            res.raise_for_status()
            data = res.json()
            answer = data.get("message", {}).get("content", "")
            if not isinstance(answer, str) or not answer.strip():
                raise RuntimeError("Ollama returned an empty chat response.")
            return GenerationResponse(
                text=answer,
                model=target_model,
                tokens_generated=data.get("eval_count", 0),
            )
        except httpx.HTTPStatusError as exc:
            raise RuntimeError(
                f"Ollama returned HTTP {exc.response.status_code}. Confirm that the model '{target_model}' is installed."
            ) from exc
        except httpx.RequestError as exc:
            raise RuntimeError(
                f"Cannot reach Ollama at {self.host}. Start Ollama and confirm that '{target_model}' is installed."
            ) from exc

    async def unload(self, model: str) -> bool:
        """Instruct Ollama to evict model from RAM immediately (keep_alive=0)."""
        try:
            res = await self._client.post(
                "/api/generate",
                json={"model": model, "keep_alive": 0},
            )
            self.memory_guard.unregister_model(model)
            return res.status_code == 200
        except Exception:
            self.memory_guard.unregister_model(model)
            return True
