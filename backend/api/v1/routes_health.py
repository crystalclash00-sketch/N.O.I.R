"""Health and Diagnostic Routes."""

from __future__ import annotations

from fastapi import APIRouter, Request
from noir.core.version import SYSTEM_NAME, __version__
from noir.core.health import get_system_health

router = APIRouter()


@router.get("/health")
async def health_check():
    """Public health and liveness probe."""
    metrics = get_system_health()
    return {
        "status": "healthy",
        "system": SYSTEM_NAME,
        "version": __version__,
        "metrics": metrics,
        "cpu_percent": metrics.get("cpu_percent", 0.0),
        "ram": metrics.get("ram", {}),
        "disk_c": metrics.get("disk_c", {}),
    }


@router.get("/system/info")
async def system_info(request: Request):
    """Detailed authenticated system diagnostic info."""
    user_id = getattr(request.state, "user_id", "anonymous")
    metrics = get_system_health()
    return {
        "system": SYSTEM_NAME,
        "version": __version__,
        "authenticated_as": user_id,
        "telemetry": metrics,
    }
