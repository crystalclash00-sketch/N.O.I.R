"""First-Party API Application Factory for N.O.I.R."""

from __future__ import annotations

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from noir.core.version import SYSTEM_NAME, __version__
from noir.core.health import get_system_health


def create_app() -> FastAPI:
    """Create and configure the N.O.I.R. FastAPI application."""
    app = FastAPI(
        title=f"{SYSTEM_NAME} First-Party API",
        version=__version__,
        description="First-Party Permanent API for N.O.I.R. Autonomous Ecosystem",
        docs_url="/api/docs",
        redoc_url="/api/redoc",
        openapi_url="/api/openapi.json",
    )

    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    @app.get("/api/v1/health", tags=["System"])
    async def health_check():
        """Public health and diagnostic probe."""
        health = get_system_health()
        return {
            "status": "healthy",
            "system": SYSTEM_NAME,
            "version": __version__,
            "metrics": health,
        }

    return app
