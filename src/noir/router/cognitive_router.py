"""N.O.I.R. Master Cognitive Hybrid Multi-Model Router."""

from __future__ import annotations

import logging
from typing import Optional, Dict, Any, List, AsyncIterator

from noir.models.base import GenerationResponse, ChatMessage
from noir.router.tier1_local import Tier1LocalCore
from noir.router.tier2_connectors import Tier2ExternalConnectors
from noir.router.tier3_consensus import Tier3ConsensusEngine

logger = logging.getLogger(__name__)

COMPLEX_TASK_KEYWORDS = {
    "derive", "derivation", "proof", "architecture", "refactor",
    "consensus", "verify", "benchmark",
}


class CognitiveRouter:
    """Master hybrid router arbitrating between local, external and consensus tiers."""

    def __init__(
        self,
        tier1: Optional[Tier1LocalCore] = None,
        tier2: Optional[Tier2ExternalConnectors] = None,
        consensus: Optional[Tier3ConsensusEngine] = None,
    ):
        self.tier1 = tier1 or Tier1LocalCore()
        self.tier2 = tier2 or Tier2ExternalConnectors()
        self.consensus = consensus or Tier3ConsensusEngine()

    def assess_complexity(self, text: str) -> str:
        words = set(text.lower().split())
        return "high" if any(k in words for k in COMPLEX_TASK_KEYWORDS) or len(words) > 150 else "standard"

    async def stream_local(self, prompt: str) -> AsyncIterator[str]:
        """Yield genuine token chunks from the local Ollama engine.

        Streaming is intentionally local-only. External and consensus routing
        remain explicit non-streaming operations until their adapters expose a
        compatible streaming contract.
        """
        complexity = self.assess_complexity(prompt)
        target_model = "qwen2.5:3b" if complexity == "high" else "qwen2.5:1.5b"
        stream = await self.tier1.engine.generate(
            prompt=prompt, model=target_model, stream=True
        )
        if not hasattr(stream, "__aiter__"):
            raise RuntimeError("The selected inference engine does not support token streaming.")
        async for chunk in stream:
            if chunk:
                yield chunk

    async def route(
        self,
        prompt: str,
        user_consented_external: bool = False,
        force_tier: Optional[int] = None,
        request_consensus: bool = False,
    ) -> GenerationResponse:
        complexity = self.assess_complexity(prompt)

        if request_consensus:
            t1_resp = await self.tier1.execute_task(prompt)
            responses = [{"engine": "Tier 1 (Local Qwen)", "text": t1_resp.text}]
            if user_consented_external:
                self.tier2.grant_consent()
                try:
                    t2_resp = await self.tier2.execute_task(prompt, "Authorized_External_Bridge")
                    responses.append({"engine": "Tier 2 (External)", "text": t2_resp.text})
                except Exception:
                    logger.exception("External consensus provider failed")
            return self.consensus.synthesize(prompt, responses)

        if force_tier == 2:
            if not user_consented_external:
                raise PermissionError("User consent required for Tier 2 external routing.")
            self.tier2.grant_consent()
            return await self.tier2.execute_task(prompt)

        target_model = "qwen2.5:3b" if complexity == "high" else "qwen2.5:1.5b"
        return await self.tier1.execute_task(prompt, model=target_model)

    async def chat(
        self,
        messages: List[ChatMessage],
        force_tier: Optional[int] = None,
    ) -> GenerationResponse:
        last_turn = messages[-1].content if messages else ""
        complexity = self.assess_complexity(last_turn)
        target_model = "qwen2.5:3b" if complexity == "high" else "qwen2.5:1.5b"
        return await self.tier1.chat(messages=messages, model=target_model)
