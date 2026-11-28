"""Specialized Master-of-Experts Agents Routes."""

from __future__ import annotations

from fastapi import APIRouter, Request
from noir.agents import get_default_agent_registry

router = APIRouter()


@router.get("/agents")
async def list_agents(request: Request):
    """List all registered expert agents and their capabilities."""
    registry = get_default_agent_registry()
    agents = registry.list_agents()
    return {"agents": agents, "count": len(agents)}
