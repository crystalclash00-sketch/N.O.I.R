"""N.O.I.R. Versioned API v1 Router Aggregator."""

from __future__ import annotations

from fastapi import APIRouter

from backend.api.v1.routes_health import router as health_router
from backend.api.v1.routes_auth import router as auth_router
from backend.api.v1.routes_chat import router as chat_router
from backend.api.v1.routes_models import router as models_router
from backend.api.v1.routes_tasks import router as tasks_router
from backend.api.v1.routes_sync import router as sync_router
from backend.api.v1.routes_memory import router as memory_router
from backend.api.v1.routes_agents import router as agents_router
from backend.api.v1.routes_swarm import router as swarm_router
from backend.api.v1.routes_secretary import router as secretary_router
from backend.api.v1.routes_study import router as study_router
from backend.api.v1.routes_tools import router as tools_router
from backend.api.v1.routes_voice import router as voice_router
from backend.api.v1.routes_skills import router as skills_router

v1_router = APIRouter(prefix="/api/v1")

v1_router.include_router(health_router, tags=["Health & System"])
v1_router.include_router(auth_router, tags=["Authentication & Devices"])
v1_router.include_router(chat_router, tags=["Chat & Inference"])
v1_router.include_router(models_router, tags=["Model Management"])
v1_router.include_router(tasks_router, tags=["Personal Secretary & Tasks"])
v1_router.include_router(sync_router, tags=["Cross-Device Sync"])
v1_router.include_router(memory_router, tags=["Persistent Memory"])
v1_router.include_router(agents_router, tags=["Specialized Agents"])
v1_router.include_router(swarm_router, tags=["Asynchronous Task Swarm"])
v1_router.include_router(secretary_router, tags=["Personal Secretary & Daily Agenda"])
v1_router.include_router(study_router, tags=["HSC Science Study Management"])
v1_router.include_router(tools_router, tags=["Autonomous System Tools & Sandbox"])
v1_router.include_router(voice_router, tags=["N.O.I.R. Obsidian Voice Identity"])
v1_router.include_router(skills_router, tags=["Agent Skills"])

__all__ = ["v1_router"]
