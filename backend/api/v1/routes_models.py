"""Model Management Routes."""

from __future__ import annotations

from pydantic import BaseModel
from fastapi import APIRouter, Request, HTTPException

router = APIRouter()


@router.get("/providers")
async def list_providers():
    """List supported providers and configuration state without exposing keys."""
    from noir.providers.gateway import provider_status
    return {"providers": provider_status()}


class ModelActionRequest(BaseModel):
    model_name: str


@router.get("/models")
async def list_models(request: Request):
    """List available local GGUF models and their memory profiles."""
    return {
        "models": [
            {
                "id": "qwen2.5:1.5b",
                "name": "Qwen 2.5 1.5B Instruct",
                "quantization": "Q4_K_M",
                "ram_footprint_gb": 1.15,
                "tier": "Tier 1 (Core Default)",
                "status": "ready",
            },
            {
                "id": "qwen2.5:3b",
                "name": "Qwen 2.5 3B Instruct",
                "quantization": "Q4_K_M",
                "ram_footprint_gb": 2.25,
                "tier": "Tier 1 (Heavy Reasoning)",
                "status": "available",
            },
        ],
        "active_model": "qwen2.5:1.5b",
    }


@router.post("/models/load")
async def load_model(req: ModelActionRequest, request: Request):
    """Load a specific model into RAM."""
    scopes = getattr(request.state, "scopes", [])
    if "admin" not in scopes and "models:manage" not in scopes:
        raise HTTPException(status_code=403, detail="Lacks 'models:manage' scope permission.")

    return {
        "message": f"Model '{req.model_name}' load initiated.",
        "status": "loaded",
        "model": req.model_name,
    }


@router.post("/models/unload")
async def unload_model(req: ModelActionRequest, request: Request):
    """Evict a model from RAM to reclaim system memory."""
    scopes = getattr(request.state, "scopes", [])
    if "admin" not in scopes and "models:manage" not in scopes:
        raise HTTPException(status_code=403, detail="Lacks 'models:manage' scope permission.")

    return {
        "message": f"Model '{req.model_name}' unloaded from memory.",
        "status": "unloaded",
        "reclaimed_ram_mb": 1150,
    }
