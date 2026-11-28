"""Tier 2 — Optional External AI Connectors with strict user consent gates."""

from __future__ import annotations

from typing import Optional
from noir.models.base import GenerationResponse
from noir.router.credential_stripper import strip_sensitive_credentials


class Tier2ExternalConnectors:
    """Optional external bridges requiring explicit owner consent per session."""

    def __init__(self):
        self._user_consented: bool = False

    def grant_consent(self) -> None:
        """Owner explicitly permits data forwarding to an external free connector."""
        self._user_consented = True

    def revoke_consent(self) -> None:
        """Revoke external connector permissions."""
        self._user_consented = False

    async def execute_task(
        self,
        prompt: str,
        connector_name: str = "external_bridge",
    ) -> GenerationResponse:
        """Execute task through external connector with strict credential stripping."""
        if not self._user_consented:
            raise PermissionError(
                "Tier 2 External Connector blocked: User consent not granted. "
                "Explicit opt-in is required before forwarding data outside the local host."
            )

        # 1. Enforce Credential Stripping
        safe_prompt = strip_sensitive_credentials(prompt)

        # 2. Simulated authorized external bridge response
        return GenerationResponse(
            text=f"[{connector_name.upper()} Connector (Sanitized)] Response to: '{safe_prompt[:80]}...'",
            model=connector_name,
            finish_reason="stop",
        )
