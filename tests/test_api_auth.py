"""Unit tests for N.O.I.R. First-Party Security & Authentication Manager."""

import pytest
from pathlib import Path

from backend.db.database import Database
from backend.auth.security import (
    generate_secure_api_key,
    hash_api_key,
    verify_key_hash,
    validate_scopes,
)
from backend.auth.manager import AuthManager


def test_api_key_generation_and_hashing():
    key = generate_secure_api_key()
    assert key.startswith("noir_sk_")
    assert len(key) > 40

    hashed = hash_api_key(key)
    assert len(hashed) == 64  # SHA-256 hex string
    assert verify_key_hash(key, hashed)
    assert not verify_key_hash("noir_sk_invalid", hashed)


def test_scope_validation():
    user_scopes = ["chat", "tasks:read"]
    assert validate_scopes(user_scopes, "chat")
    assert validate_scopes(user_scopes, "tasks:read")
    assert not validate_scopes(user_scopes, "admin")

    # Admin scope has universal bypass
    admin_scopes = ["admin"]
    assert validate_scopes(admin_scopes, "chat")
    assert validate_scopes(admin_scopes, "models:manage")


def test_auth_manager_lifecycle(tmp_path: Path):
    db_file = tmp_path / "test_auth.sqlite3"
    db = Database(db_path=db_file)
    mgr = AuthManager(db=db)

    # 1. Verify Owner
    owner = mgr.get_owner()
    assert owner["username"] == "owner"
    assert owner["role"] == "admin"

    # 2. Create Scoped Key
    key_record = mgr.create_api_key(
        user_id=owner["user_id"],
        name="Test Mobile Key",
        scopes=["chat", "tasks:read"],
    )
    assert key_record["key_id"].startswith("key_")
    assert key_record["api_key"].startswith("noir_sk_")
    raw_key = key_record["api_key"]

    # 3. Validate Key with Valid Scope
    valid_record = mgr.validate_key(raw_key, required_scope="chat")
    assert valid_record is not None
    assert valid_record["user_id"] == owner["user_id"]

    # 4. Validate Key with Missing Scope
    assert mgr.validate_key(raw_key, required_scope="admin") is None

    # 5. List Keys
    keys = mgr.list_keys(user_id=owner["user_id"])
    assert len(keys) == 1
    assert keys[0]["name"] == "Test Mobile Key"

    # 6. Revoke Key
    revoked = mgr.revoke_key(key_record["key_id"], user_id=owner["user_id"])
    assert revoked is True
    assert mgr.validate_key(raw_key, required_scope="chat") is None

    # 7. Device Registration
    device = mgr.register_device(
        user_id=owner["user_id"],
        device_name="Pixel 8 Pro",
        public_key="test_public_key_abc",
    )
    assert device["device_name"] == "Pixel 8 Pro"
    devices = mgr.list_devices(user_id=owner["user_id"])
    assert len(devices) == 1
