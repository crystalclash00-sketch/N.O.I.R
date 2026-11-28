"""N.O.I.R. Master Cognitive Hybrid Multi-Model Router."""

from __future__ import annotations

import logging
from typing import Optional, Dict, Any, List

from noir.models.base import GenerationResponse, ChatMessage
from noir.router.tier1_local import Tier1LocalCore
from noir.router.tier2_connectors import Tier2ExternalConnectors
from noir.router.tier3_consensus import Tier3ConsensusEngine

logger = logging.getLogger(__name__)

COMPLEX_TASK_KEYWORDS = {
    "derive",
    "derivation",
    "proof",
    "architecture",
    "refactor",
    "consensus",
    "verify",
    "benchmark",
}


class CognitiveRouter:
    """Master hybrid router arbitrating between Tier 1, Tier 2, and Tier 3."""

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
        """Categorize task complexity as 'standard' or 'high'."""
        words = set(text.lower().split())
        if any(keyword in words for keyword in COMPLEX_TASK_KEYWORDS) or len(words) > 150:
            return "high"
        return "standard"

    async def route(
        self,
        prompt: str,
        user_consented_external: bool = False,
        force_tier: Optional[int] = None,
        request_consensus: bool = False,
    ) -> GenerationResponse:
        """Route prompt to the appropriate tier according to policy and resource constraints."""
        complexity = self.assess_complexity(prompt)

        # 1. Tier 3 — Multi-Engine Consensus Mode (if requested and authorized)
        if request_consensus:
            # Query Tier 1 local core
            t1_resp = await self.tier1.execute_task(prompt)
            responses = [{"engine": "Tier 1 (Local Qwen)", "text": t1_resp.text}]

            # If user consented to Tier 2, include external connector for cross-check
            if user_consented_external:
                self.tier2.grant_consent()
                try:
                    t2_resp = await self.tier2.execute_task(prompt, "Authorized_External_Bridge")
                    responses.append({"engine": "Tier 2 (External)", "text": t2_resp.text})
                except Exception:
                    pass

            return self.consensus.synthesize(prompt, responses)

        # 2. Tier 2 — Explicit External Connector (Consent required)
        if force_tier == 2:
            if not user_consented_external:
                raise PermissionError("User consent required for Tier 2 external routing.")
            self.tier2.grant_consent()
            return await self.tier2.execute_task(prompt)

        # 3. Tier 1 — Offline Local Core (Default Sovereign)
        target_model = "qwen2.5:3b" if complexity == "high" else "qwen2.5:1.5b"
        return await self.tier1.execute_task(prompt, model=target_model)

    async def chat(
        self,
        messages: List[ChatMessage],
        force_tier: Optional[int] = None,
    ) -> GenerationResponse:
        """Route multi-turn chat interaction."""
        last_turn = messages[-1].content if messages else ""
        complexity = self.assess_complexity(last_turn)
        target_model = "qwen2.5:3b" if complexity == "high" else "qwen2.5:1.5b"

        return await self.tier1.chat(messages=messages, model=target_model)
