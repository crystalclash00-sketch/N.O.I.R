"""N.O.I.R. Authentication & Access Control Manager."""

from __future__ import annotations

import uuid
from datetime import datetime, timezone, timedelta
from typing import Dict, List, Optional, Any

from backend.db.database import Database
from backend.auth.security import (
    generate_secure_api_key,
    hash_api_key,
    validate_scopes,
    DEFAULT_SCOPES,
    ADMIN_SCOPES,
)


class AuthManager:
    """Manages users, scoped API keys, device registration, and audit logs."""

    def __init__(self, db: Optional[Database] = None):
        self.db = db or Database()

    def get_owner(self) -> Dict[str, Any]:
        """Fetch the primary system owner."""
        with self.db.get_connection() as conn:
            cursor = conn.execute("SELECT * FROM users WHERE role = 'admin' LIMIT 1;")
            row = cursor.fetchone()
            if row:
                return dict(row)
            # Create default owner if missing
            user_id = "usr_owner_001"
            conn.execute(
                "INSERT OR IGNORE INTO users (user_id, username, role) VALUES (?, ?, ?);",
                (user_id, "owner", "admin"),
            )
            conn.commit()
            return {"user_id": user_id, "username": "owner", "role": "admin"}

    def create_api_key(
        self,
        user_id: str,
        name: str,
        scopes: Optional[List[str]] = None,
        expires_in_days: Optional[int] = None,
    ) -> Dict[str, Any]:
        """Generate, hash, and persist a new scoped API key.

        Returns the full record including the raw key (shown only once).
        """
        raw_key = generate_secure_api_key()
        key_hash = hash_api_key(raw_key)
        key_id = f"key_{uuid.uuid4().hex[:12]}"

        user_scopes = scopes or DEFAULT_SCOPES
        scopes_str = ",".join(user_scopes)

        expires_at = None
        if expires_in_days:
            expires_at = (datetime.now(timezone.utc) + timedelta(days=expires_in_days)).isoformat()

        with self.db.get_connection() as conn:
            conn.execute(
                """
                INSERT INTO api_keys (key_id, user_id, name, key_hash, scopes, expires_at)
                VALUES (?, ?, ?, ?, ?, ?);
                """,
                (key_id, user_id, name, key_hash, scopes_str, expires_at),
            )
            conn.commit()

        return {
            "key_id": key_id,
            "api_key": raw_key,  # Presented once
            "name": name,
            "scopes": user_scopes,
            "user_id": user_id,
            "expires_at": expires_at,
        }

    def validate_key(
        self,
        raw_key: str,
        required_scope: Optional[str] = None,
    ) -> Optional[Dict[str, Any]]:
        """Validate an API key and verify required permission scope."""
        if not raw_key.startswith("noir_sk_"):
            return None

        presented_hash = hash_api_key(raw_key)

        with self.db.get_connection() as conn:
            cursor = conn.execute(
                """
                SELECT k.*, u.username, u.role
                FROM api_keys k
                JOIN users u ON k.user_id = u.user_id
                WHERE k.key_hash = ? AND k.revoked = 0;
                """,
                (presented_hash,),
            )
            row = cursor.fetchone()
            if not row:
                return None

            key_data = dict(row)

            # Check expiration if set
            if key_data.get("expires_at"):
                exp = datetime.fromisoformat(key_data["expires_at"])
                if datetime.now(timezone.utc) > exp:
                    return None

            # Check scope
            if required_scope:
                if not validate_scopes(key_data["scopes"], required_scope):
                    return None

            # Update last_used_at timestamp
            conn.execute(
                "UPDATE api_keys SET last_used_at = CURRENT_TIMESTAMP WHERE key_id = ?;",
                (key_data["key_id"],),
            )
            conn.commit()

            return key_data

    def list_keys(self, user_id: str) -> List[Dict[str, Any]]:
        """List active and historical API keys (omits secret hashes)."""
        with self.db.get_connection() as conn:
            cursor = conn.execute(
                """
                SELECT key_id, user_id, name, scopes, created_at, expires_at, revoked, last_used_at
                FROM api_keys
                WHERE user_id = ?
                ORDER BY created_at DESC;
                """,
                (user_id,),
            )
            keys = []
            for row in cursor.fetchall():
                d = dict(row)
                d["scopes"] = d["scopes"].split(",")
                keys.append(d)
            return keys

    def revoke_key(self, key_id: str, user_id: str) -> bool:
        """Instantly revoke an API key."""
        with self.db.get_connection() as conn:
            cursor = conn.execute(
                "UPDATE api_keys SET revoked = 1 WHERE key_id = ? AND user_id = ?;",
                (key_id, user_id),
            )
            conn.commit()
            return cursor.rowcount > 0

    def register_device(
        self,
        user_id: str,
        device_name: str,
        public_key: Optional[str] = None,
        device_id: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Register or update an authorized user device."""
        dev_id = device_id or f"dev_{uuid.uuid4().hex[:12]}"
        with self.db.get_connection() as conn:
            conn.execute(
                """
                INSERT INTO devices (device_id, user_id, device_name, public_key)
                VALUES (?, ?, ?, ?)
                ON CONFLICT(device_id) DO UPDATE SET
                    device_name = excluded.device_name,
                    public_key = excluded.public_key,
                    last_seen_at = CURRENT_TIMESTAMP;
                """,
                (dev_id, user_id, device_name, public_key),
            )
            conn.commit()
        return {"device_id": dev_id, "device_name": device_name, "user_id": user_id}

    def list_devices(self, user_id: str) -> List[Dict[str, Any]]:
        """List all devices registered to a user."""
        with self.db.get_connection() as conn:
            cursor = conn.execute(
                "SELECT * FROM devices WHERE user_id = ? ORDER BY last_seen_at DESC;",
                (user_id,),
            )
            return [dict(r) for r in cursor.fetchall()]

    def log_audit(
        self,
        user_id: Optional[str],
        key_id: Optional[str],
        action: str,
        endpoint: str,
        ip_address: Optional[str] = None,
        status_code: Optional[int] = None,
    ) -> None:
        """Record an immutable security event."""
        with self.db.get_connection() as conn:
            conn.execute(
                """
                INSERT INTO audit_logs (user_id, key_id, action, endpoint, ip_address, status_code)
                VALUES (?, ?, ?, ?, ?, ?);
                """,
                (user_id, key_id, action, endpoint, ip_address, status_code),
            )
            conn.commit()
