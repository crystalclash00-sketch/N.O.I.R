"""First-Party API Application Factory for N.O.I.R."""

from __future__ import annotations

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from noir.core.version import SYSTEM_NAME, __version__
from noir.core.config import NoirConfig
from backend.api.middleware import FirstPartyAuthMiddleware
from backend.auth.manager import AuthManager
from backend.db.database import Database
from backend.api.v1.router import v1_router


def create_app(config: NoirConfig | None = None, db: Database | None = None) -> FastAPI:
    """Create and configure the N.O.I.R. FastAPI application."""
    cfg = config or NoirConfig.load()

    app = FastAPI(
        title=f"{SYSTEM_NAME} First-Party API",
        version=__version__,
        description="First-Party Permanent API for N.O.I.R. Autonomous Multimodal Ecosystem",
        docs_url="/api/docs",
        redoc_url="/api/redoc",
        openapi_url="/api/openapi.json",
    )

    if db is not None:
        app.state.db = db

    # 1. CORS Middleware
    app.add_middleware(
        CORSMiddleware,
        allow_origins=cfg.api.cors_origins + ["*"],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    # 2. First-Party Authentication & Security Audit Middleware
    if cfg.api.enable_auth:
        auth_mgr = AuthManager(db=db) if db is not None else None
        app.add_middleware(FirstPartyAuthMiddleware, auth_manager=auth_mgr)

    # 3. Mount Versioned First-Party Routes
    app.include_router(v1_router)

    # 4. Mount Built Desktop Web UI if available
    from pathlib import Path
    from fastapi.staticfiles import StaticFiles
    dist_dir = Path(__file__).resolve().parent.parent.parent.parent / "apps" / "desktop" / "dist"
    if dist_dir.exists() and (dist_dir / "index.html").exists():
        app.mount("/", StaticFiles(directory=str(dist_dir), html=True), name="desktop_ui")

    return app
