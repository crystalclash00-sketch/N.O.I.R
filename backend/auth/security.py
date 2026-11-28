"""N.O.I.R. First-Party Security & Cryptographic Key Management."""

from __future__ import annotations

import hashlib
import secrets
import base64
from typing import List, Set


KEY_PREFIX = "noir_sk_"
DEFAULT_SCOPES = [
    "chat",
    "tasks:read",
    "tasks:write",
    "memory:read",
    "memory:write",
    "secretary:read",
    "secretary:write",
    "study:read",
    "study:write",
    "tools:read",
    "tools:execute",
    "voice:synthesize",
    "voice:transcribe",
]
ADMIN_SCOPES = [
    "admin",
    "chat",
    "models:manage",
    "agents:manage",
    "swarm:manage",
    "tasks:read",
    "tasks:write",
    "memory:read",
    "memory:write",
    "secretary:read",
    "secretary:write",
    "study:read",
    "study:write",
    "tools:read",
    "tools:execute",
    "voice:synthesize",
    "voice:transcribe",
    "device:sync",
]


def generate_secure_api_key() -> str:
    """Generate a high-entropy, 256-bit cryptographically secure API key.

    Format: noir_sk_<32-bytes-urlsafe-base64>
    """
    token_bytes = secrets.token_bytes(32)
    token_str = base64.urlsafe_b64encode(token_bytes).decode("ascii").rstrip("=")
    return f"{KEY_PREFIX}{token_str}"


def hash_api_key(api_key: str) -> str:
    """Hash an API key using SHA-256 for secure database storage.

    Plaintext keys are never persisted to disk.
    """
    return hashlib.sha256(api_key.encode("utf-8")).hexdigest()


def verify_key_hash(presented_key: str, stored_hash: str) -> bool:
    """Constant-time comparison to avoid timing attacks."""
    presented_hash = hash_api_key(presented_key)
    return secrets.compare_digest(presented_hash, stored_hash)


def validate_scopes(user_scopes: List[str] | str, required_scope: str) -> bool:
    """Check if the presented key has the required authorization scope."""
    if isinstance(user_scopes, str):
        scopes_set: Set[str] = set(user_scopes.split(","))
    else:
        scopes_set = set(user_scopes)

    # Admin scope has universal authority
    if "admin" in scopes_set:
        return True

    return required_scope in scopes_set
