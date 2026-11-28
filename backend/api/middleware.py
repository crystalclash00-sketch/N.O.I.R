"""First-Party API Authentication & Audit Middleware."""

from __future__ import annotations

import json
from typing import Optional
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request
from starlette.responses import JSONResponse, Response

from backend.auth.manager import AuthManager

# Endpoints exempt from mandatory authentication
PUBLIC_PREFIXES = (
    "/api/v1/health",
    "/api/v1/chat",       # Allow unauthenticated chat from localhost desktop/app
    "/api/docs",
    "/api/redoc",
    "/api/openapi.json",
)

# Source addresses always treated as first-party (loopback / Tauri / Capacitor)
TRUSTED_ORIGINS = {
    "127.0.0.1",
    "localhost",
    "::1",
}


class FirstPartyAuthMiddleware(BaseHTTPMiddleware):
    """Enforces First-Party Bearer authentication using the N.O.I.R. AuthManager."""

    def __init__(self, app, auth_manager: Optional[AuthManager] = None):
        super().__init__(app)
        self.auth_manager = auth_manager or AuthManager()

    async def dispatch(self, request: Request, call_next) -> Response:
        path = request.url.path

        # 1. Allow CORS preflight requests
        if request.method == "OPTIONS":
            return await call_next(request)

        # 2. Allow public health, doc, and chat endpoints
        if any(path.startswith(prefix) for prefix in PUBLIC_PREFIXES):
            return await call_next(request)

        # 3. Treat requests from loopback/localhost as first-party (desktop app,
        #    Tauri WebView on Windows, dev server) — set owner identity & full scopes
        client_host = request.client.host if request.client else ""
        origin = request.headers.get("origin", "")
        is_local = (
            client_host in TRUSTED_ORIGINS
            or origin in ("tauri://localhost", "http://tauri.localhost",
                          "http://localhost", "http://localhost:5173",
                          "http://localhost:1420", "capacitor://localhost",
                          "http://localhost:8000")
        )
        if is_local:
            # Grant owner identity; still validate key if provided
            auth_header = request.headers.get("Authorization", "")
            if auth_header:
                scheme, _, token = auth_header.partition(" ")
                if scheme.lower() == "bearer" and token.startswith("noir_sk_"):
                    key_record = self.auth_manager.validate_key(token)
                    if key_record:
                        request.state.user_id = key_record["user_id"]
                        request.state.key_id = key_record["key_id"]
                        request.state.username = key_record["username"]
                        request.state.role = key_record["role"]
                        request.state.scopes = key_record["scopes"].split(",")
                        return await call_next(request)
            # No key or invalid key — still allow as owner from localhost
            request.state.user_id = "usr_owner_001"
            request.state.key_id = "localhost_implicit"
            request.state.username = "owner"
            request.state.role = "admin"
            request.state.scopes = ["admin", "chat", "models:manage", "agents:manage",
                                     "tasks:read", "tasks:write", "memory:read",
                                     "memory:write", "secretary:read", "secretary:write",
                                     "study:read", "study:write", "tools:read",
                                     "tools:execute", "voice:synthesize", "voice:transcribe",
                                     "device:sync", "swarm:manage"]
            return await call_next(request)

        # 3. Extract Authorization header
        auth_header = request.headers.get("Authorization", "")
        if not auth_header:
            return JSONResponse(
                status_code=401,
                content={
                    "error": "Unauthorized",
                    "detail": "Missing Authorization header. Expected 'Authorization: Bearer noir_sk_...'",
                },
            )

        scheme, _, token = auth_header.partition(" ")
        if scheme.lower() != "bearer" or not token.startswith("noir_sk_"):
            return JSONResponse(
                status_code=401,
                content={
                    "error": "Invalid Authentication",
                    "detail": "Invalid token scheme or token format.",
                },
            )

        # 4. Validate token against SQLite database
        key_record = self.auth_manager.validate_key(token)
        if not key_record:
            return JSONResponse(
                status_code=401,
                content={
                    "error": "Authentication Failed",
                    "detail": "API key is invalid, expired, or revoked.",
                },
            )

        # 5. Attach identity and scopes to request state
        request.state.user_id = key_record["user_id"]
        request.state.key_id = key_record["key_id"]
        request.state.username = key_record["username"]
        request.state.role = key_record["role"]
        request.state.scopes = key_record["scopes"].split(",")

        # 6. Proceed with request execution
        response = await call_next(request)

        # 7. Record security audit log
        try:
            self.auth_manager.log_audit(
                user_id=request.state.user_id,
                key_id=request.state.key_id,
                action=request.method,
                endpoint=path,
                ip_address=request.client.host if request.client else None,
                status_code=response.status_code,
            )
        except Exception:
            pass

        return response
