"""Optional first-party gateway to supported hosted model APIs.

Credentials are read only from the backend process environment. They are never
stored in the repository or returned by the API.
"""
from __future__ import annotations

import os
from typing import Any

import httpx

from noir.router.credential_stripper import strip_sensitive_credentials

PROVIDERS: dict[str, dict[str, str]] = {
    "gemini": {"label": "Google Gemini", "key": "GEMINI_API_KEY", "model": "gemini-2.5-flash"},
    "openai": {"label": "OpenAI", "key": "OPENAI_API_KEY", "model": "gpt-4.1-mini"},
    "claude": {"label": "Anthropic Claude", "key": "ANTHROPIC_API_KEY", "model": "claude-sonnet-4-20250514"},
    "grok": {"label": "xAI Grok", "key": "XAI_API_KEY", "model": "grok-3-mini"},
    "deepseek": {"label": "DeepSeek", "key": "DEEPSEEK_API_KEY", "model": "deepseek-chat"},
}

OPENAI_COMPATIBLE = {
    "openai": "https://api.openai.com/v1",
    "grok": "https://api.x.ai/v1",
    "deepseek": "https://api.deepseek.com/v1",
}


class ProviderUnavailable(RuntimeError):
    """A supported provider is not configured or did not return a valid answer."""


def provider_status() -> list[dict[str, Any]]:
    """Return provider readiness without exposing credentials."""
    rows = []
    for name, meta in PROVIDERS.items():
        rows.append({
            "id": name,
            "name": meta["label"],
            "configured": bool(os.getenv(meta["key"])),
            "model": os.getenv(f"NOIR_{name.upper()}_MODEL", meta["model"]),
        })
    rows.extend([
        {"id": "local", "name": "Local Ollama", "configured": True, "model": "qwen2.5:1.5b"},
        {"id": "meta_muse", "name": "Meta Muse", "configured": False, "model": None, "availability": "No supported public developer API verified"},
        {"id": "antigravity", "name": "Google Antigravity", "configured": False, "model": None, "availability": "IDE/agent product; no supported chat inference API adapter"},
        {"id": "claude_code", "name": "Claude Code", "configured": False, "model": None, "availability": "Developer CLI; not a hosted model API"},
    ])
    return rows


async def generate(provider: str, prompt: str, *, google_search: bool = False) -> tuple[str, str]:
    """Generate one response from an explicitly selected hosted provider."""
    name = provider.strip().lower()
    if name not in PROVIDERS:
        if name in {"meta_muse", "antigravity", "claude_code"}:
            raise ProviderUnavailable(
                f"{name} does not currently expose a supported hosted chat API adapter in N.O.I.R.; "
                "it will not be simulated or reported as connected."
            )
        raise ProviderUnavailable(f"Unsupported provider '{name}'.")
    meta = PROVIDERS[name]
    api_key = os.getenv(meta["key"])
    if not api_key:
        raise ProviderUnavailable(f"{meta['label']} is not configured. Set {meta['key']} in the backend environment.")

    # Strip obvious credentials and personal contact strings before forwarding.
    prompt = strip_sensitive_credentials(prompt)
    model = os.getenv(f"NOIR_{name.upper()}_MODEL", meta["model"])
    timeout = httpx.Timeout(90.0, connect=15.0)
    async with httpx.AsyncClient(timeout=timeout) as client:
        try:
            if name == "gemini":
                payload: dict[str, Any] = {
                    "contents": [{"role": "user", "parts": [{"text": prompt}]}],
                    "generationConfig": {"temperature": 0.7, "maxOutputTokens": 4096},
                }
                if google_search:
                    payload["tools"] = [{"google_search": {}}]
                response = await client.post(
                    f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent",
                    params={"key": api_key},
                    json=payload,
                )
                response.raise_for_status()
                data = response.json()
                parts = data.get("candidates", [{}])[0].get("content", {}).get("parts", [])
                answer = "".join(p.get("text", "") for p in parts if isinstance(p, dict))
            elif name == "claude":
                response = await client.post(
                    "https://api.anthropic.com/v1/messages",
                    headers={"x-api-key": api_key, "anthropic-version": "2023-06-01"},
                    json={
                        "model": model,
                        "max_tokens": 4096,
                        "messages": [{"role": "user", "content": prompt}],
                    },
                )
                response.raise_for_status()
                data = response.json()
                answer = "".join(
                    block.get("text", "") for block in data.get("content", [])
                    if block.get("type") == "text"
                )
            else:
                response = await client.post(
                    f"{OPENAI_COMPATIBLE[name]}/chat/completions",
                    headers={"Authorization": f"Bearer {api_key}"},
                    json={
                        "model": model,
                        "messages": [{"role": "user", "content": prompt}],
                        "temperature": 0.7,
                        "max_tokens": 4096,
                    },
                )
                response.raise_for_status()
                data = response.json()
                answer = data.get("choices", [{}])[0].get("message", {}).get("content", "")
                if isinstance(answer, list):
                    answer = "".join(
                        item.get("text", "") for item in answer if isinstance(item, dict)
                    )
        except httpx.HTTPStatusError as exc:
            status = exc.response.status_code
            detail = exc.response.text[:500]
            raise ProviderUnavailable(f"{meta['label']} returned HTTP {status}: {detail}") from exc
        except httpx.RequestError as exc:
            raise ProviderUnavailable(f"Could not reach {meta['label']}: {exc}") from exc

    if not isinstance(answer, str) or not answer.strip():
        raise ProviderUnavailable(f"{meta['label']} returned an empty or unsupported response.")
    return answer.strip(), f"{name}:{model}"
