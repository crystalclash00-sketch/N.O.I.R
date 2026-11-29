"""Tier 2 — Optional hosted AI providers with explicit owner consent."""

from __future__ import annotations

import os

from noir.models.base import GenerationResponse
from noir.router.credential_stripper import strip_sensitive_credentials


class Tier2ExternalConnectors:
    """Optional hosted providers; never fabricates a response when unconfigured."""

    def __init__(self):
        self._user_consented: bool = False

    def grant_consent(self) -> None:
        self._user_consented = True

    def revoke_consent(self) -> None:
        self._user_consented = False

    async def execute_task(
        self,
        prompt: str,
        connector_name: str = "external_bridge",
    ) -> GenerationResponse:
        if not self._user_consented:
            raise PermissionError(
                "Tier 2 External Connector blocked: explicit owner consent is required."
            )

        # The cognitive router can supply a provider directly, or use an owner-
        # selected default for legacy consensus workflows.
        provider = connector_name.lower()
        if provider not in {"gemini", "openai", "claude", "grok", "deepseek"}:
            provider = os.getenv("NOIR_DEFAULT_EXTERNAL_PROVIDER", "").strip().lower()
        if not provider:
            raise RuntimeError(
                "No hosted provider selected. Set NOIR_DEFAULT_EXTERNAL_PROVIDER "
                "or select a provider in N.O.I.R. Settings."
            )

        safe_prompt = strip_sensitive_credentials(prompt)
        from noir.providers.gateway import generate
        answer, model = await generate(provider, safe_prompt)
        return GenerationResponse(
            text=answer,
            model=model,
            finish_reason="stop",
        )
