"""Unit tests for N.O.I.R. Cognitive Hybrid Multi-Model Router."""

import pytest
from noir.router.credential_stripper import strip_sensitive_credentials
from noir.router.cognitive_router import CognitiveRouter
from noir.router.tier3_consensus import Tier3ConsensusEngine


def test_credential_stripping():
    raw_prompt = "My api_key='sk_test_1234567890abcdef' and noir_sk_aHeLESY2HVuroZpoz_hfIvAtPNgjDhwSP4MaI_xK668 with email test@example.com"
    clean = strip_sensitive_credentials(raw_prompt)

    assert "sk_test_1234567890abcdef" not in clean
    assert "noir_sk_" not in clean
    assert "test@example.com" not in clean
    assert "[REDACTED_API_KEY]" in clean or "[REDACTED" in clean


def test_complexity_assessment():
    router = CognitiveRouter()
    assert router.assess_complexity("Hello how are you?") == "standard"
    assert router.assess_complexity("Derive the mathematical proof for relativistic energy") == "high"


@pytest.mark.asyncio
async def test_tier1_routing(monkeypatch):
    from noir.models.base import GenerationResponse

    router = CognitiveRouter()

    async def fake_execute(prompt, **kwargs):
        return GenerationResponse(text="Entanglement is a quantum correlation.", model="qwen2.5:1.5b")

    monkeypatch.setattr(router.tier1, "execute_task", fake_execute)
    res = await router.route("What is quantum entanglement?")
    assert res.text != ""
    assert "qwen2.5" in res.model


@pytest.mark.asyncio
async def test_tier2_consent_gate(monkeypatch):
    router = CognitiveRouter()

    # Without consent -> raises PermissionError
    with pytest.raises(PermissionError):
        await router.route("External query", user_consented_external=False, force_tier=2)

    # With consent, route through the configured real provider adapter.
    monkeypatch.setenv("NOIR_DEFAULT_EXTERNAL_PROVIDER", "gemini")

    async def fake_generate(provider, prompt, **kwargs):
        assert provider == "gemini"
        assert "secret12345678" not in prompt
        return "Verified external response.", "gemini:test-model"

    monkeypatch.setattr("noir.providers.gateway.generate", fake_generate)
    res = await router.route(
        "External query with my api_key='secret12345678'",
        user_consented_external=True,
        force_tier=2,
    )
    assert res.text == "Verified external response."
    assert res.model == "gemini:test-model"


def test_tier3_consensus_synthesis():
    engine = Tier3ConsensusEngine()
    responses = [
        {"engine": "Local_Qwen", "text": "Newton's second law is F = ma."},
        {"engine": "External_Verifier", "text": "Newton's second law relates force, mass, and acceleration as F = ma."},
    ]
    res = engine.synthesize("State Newton's second law", responses)
    assert "Consensus Synthesis" in res.text
    assert "F = ma" in res.text
    assert "consensus" in res.model
