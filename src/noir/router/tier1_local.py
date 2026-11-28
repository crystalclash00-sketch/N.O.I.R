"""Tier 1 — Offline Local Core Router Module."""

from __future__ import annotations

from typing import List, Optional
from noir.models.base import GenerationResponse, ChatMessage
from noir.models.ollama import OllamaEngine


class Tier1LocalCore:
    """Default local sovereign reasoning engine (Zero Paid APIs, 100% Offline)."""

    def __init__(self, engine: Optional[OllamaEngine] = None):
        self.engine = engine or OllamaEngine()

    async def execute_task(
        self,
        prompt: str,
        model: Optional[str] = None,
        max_tokens: int = 2048,
        temperature: float = 0.7,
    ) -> GenerationResponse:
        """Execute task strictly on local CPU hardware."""
        return await self.engine.generate(
            prompt=prompt,
            model=model,
            max_tokens=max_tokens,
            temperature=temperature,
        )

    async def chat(
        self,
        messages: List[ChatMessage],
        model: Optional[str] = None,
        max_tokens: int = 2048,
        temperature: float = 0.7,
    ) -> GenerationResponse:
        """Execute multi-turn conversation locally."""
        return await self.engine.chat(
            messages=messages,
            model=model,
            max_tokens=max_tokens,
            temperature=temperature,
        )
