"""Authentication, Scoped Key Management & Device Registration Routes."""

from __future__ import annotations

from typing import List, Optional
from pydantic import BaseModel
from fastapi import APIRouter, Request, HTTPException

from backend.auth.manager import AuthManager

router = APIRouter()


class GenerateKeyRequest(BaseModel):
    name: str
    scopes: Optional[List[str]] = None
    expires_in_days: Optional[int] = None


class RegisterDeviceRequest(BaseModel):
    device_name: str
    public_key: Optional[str] = None
    device_id: Optional[str] = None


@router.post("/auth/keys/generate")
async def generate_key(req: GenerateKeyRequest, request: Request):
    """Generate a new first-party scoped API key (Admin/Owner only)."""
    user_id = getattr(request.state, "user_id", None)
    role = getattr(request.state, "role", "")
    scopes = getattr(request.state, "scopes", [])

    if role != "admin" and "admin" not in scopes:
        raise HTTPException(status_code=403, detail="Only administrator can generate scoped API keys.")

    mgr = AuthManager()
    key_info = mgr.create_api_key(
        user_id=user_id,
        name=req.name,
        scopes=req.scopes,
        expires_in_days=req.expires_in_days,
    )
    return {
        "message": "API key generated successfully. Save this key now; it cannot be retrieved again.",
        "key": key_info,
    }


@router.get("/auth/keys")
async def list_keys(request: Request):
    """List all API keys belonging to the current user."""
    user_id = getattr(request.state, "user_id", None)
    mgr = AuthManager()
    keys = mgr.list_keys(user_id=user_id)
    return {"keys": keys}


@router.delete("/auth/keys/{key_id}")
async def revoke_key(key_id: str, request: Request):
    """Revoke an active API key."""
    user_id = getattr(request.state, "user_id", None)
    mgr = AuthManager()
    success = mgr.revoke_key(key_id=key_id, user_id=user_id)
    if not success:
        raise HTTPException(status_code=404, detail="Key not found or already revoked.")
    return {"message": "Key revoked successfully.", "key_id": key_id}


@router.post("/devices/register")
async def register_device(req: RegisterDeviceRequest, request: Request):
    """Register an authorized device (Windows PC, Android Phone)."""
    user_id = getattr(request.state, "user_id", None)
    mgr = AuthManager()
    device = mgr.register_device(
        user_id=user_id,
        device_name=req.device_name,
        public_key=req.public_key,
        device_id=req.device_id,
    )
    return {"message": "Device registered successfully.", "device": device}


@router.get("/devices")
async def list_devices(request: Request):
    """List registered devices for the current user."""
    user_id = getattr(request.state, "user_id", None)
    mgr = AuthManager()
    devices = mgr.list_devices(user_id=user_id)
    return {"devices": devices}
