"""Credential and Privacy Stripper for external AI connectors."""

from __future__ import annotations

import re

# Sensitive patterns: API keys, tokens, emails, private IPs
PATTERNS = [
    (r"noir_sk_[a-zA-Z0-9_\-]{20,}", "[REDACTED_NOIR_KEY]"),
    (r"(?i)api[_-]?key\s*[:=]\s*['\"]?[a-zA-Z0-9_\-]{8,}['\"]?", "[REDACTED_API_KEY]"),
    (r"(?i)bearer\s+[a-zA-Z0-9_\-\.]{12,}", "Bearer [REDACTED_TOKEN]"),
    (r"(?i)password\s*[:=]\s*['\"]?[^\s'\"]+['\"]?", "[REDACTED_PASSWORD]"),
    (r"[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+", "[REDACTED_EMAIL]"),
    (r"\b\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3}\b", "[REDACTED_IP]"),
]


def strip_sensitive_credentials(text: str) -> str:
    """Sanitize prompt text to remove any private tokens or sensitive identities."""
    sanitized = text
    for pattern, replacement in PATTERNS:
        sanitized = re.sub(pattern, replacement, sanitized)
    return sanitized
