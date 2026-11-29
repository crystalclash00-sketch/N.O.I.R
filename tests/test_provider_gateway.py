"""Tests for safe hosted provider configuration and failure behavior."""
import pytest

from noir.providers.gateway import ProviderUnavailable, generate, provider_status


def test_provider_status_reports_readiness_without_secrets(monkeypatch):
    monkeypatch.setenv("GEMINI_API_KEY", "test-secret")
    rows = {row["id"]: row for row in provider_status()}
    assert rows["gemini"]["configured"] is True
    assert rows["openai"]["configured"] is False
    assert "key" not in rows["gemini"]
    assert "test-secret" not in repr(rows)


@pytest.mark.asyncio
async def test_missing_provider_key_fails_clearly(monkeypatch):
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)
    with pytest.raises(ProviderUnavailable, match="GEMINI_API_KEY"):
        await generate("gemini", "Hello")


@pytest.mark.asyncio
async def test_unsupported_closed_product_is_not_faked():
    with pytest.raises(ProviderUnavailable, match="does not currently expose"):
        await generate("meta_muse", "Hello")


@pytest.mark.asyncio
async def test_unknown_provider_is_rejected():
    with pytest.raises(ProviderUnavailable, match="Unsupported provider"):
        await generate("not-a-provider", "Hello")
