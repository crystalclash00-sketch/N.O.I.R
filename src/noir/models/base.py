"""Abstract base interface for N.O.I.R. inference engines."""

from __future__ import annotations

from abc import ABC, abstractmethod
from typing import AsyncIterator, Dict, List, Optional, Any
from dataclasses import dataclass


@dataclass
class GenerationResponse:
    text: str
    model: str
    tokens_generated: int = 0
    duration_seconds: float = 0.0
    finish_reason: str = "stop"


@dataclass
class ChatMessage:
    role: str  # system, user, assistant, tool
    content: str
    name: Optional[str] = None


class BaseInferenceEngine(ABC):
    """Abstract interface for local and optional external inference engines."""

    @abstractmethod
    async def is_available(self) -> bool:
        """Check if the inference backend is reachable and responsive."""
        pass

    @abstractmethod
    async def generate(
        self,
        prompt: str,
        model: Optional[str] = None,
        max_tokens: int = 2048,
        temperature: float = 0.7,
        stream: bool = False,
    ) -> GenerationResponse | AsyncIterator[str]:
        """Generate single-turn completion."""
        pass

    @abstractmethod
    async def chat(
        self,
        messages: List[ChatMessage],
        model: Optional[str] = None,
        max_tokens: int = 2048,
        temperature: float = 0.7,
        stream: bool = False,
    ) -> GenerationResponse | AsyncIterator[str]:
        """Generate multi-turn chat completion."""
        pass

    @abstractmethod
    async def unload(self, model: str) -> bool:
        """Evict model weights from RAM."""
        pass
