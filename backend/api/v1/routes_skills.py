"""Read-only skill catalogue endpoints for N.O.I.R."""
from __future__ import annotations

from fastapi import APIRouter, HTTPException, Request

from noir.skills.registry import get_default_skill_registry

router = APIRouter()


def _require_chat_scope(request: Request) -> None:
    scopes = getattr(request.state, "scopes", [])
    if scopes and "admin" not in scopes and "chat" not in scopes and "skills:read" not in scopes:
        raise HTTPException(status_code=403, detail="Lacks 'skills:read' permission.")


@router.get("/skills")
async def list_skills(request: Request):
    """List available built-in instruction packs; skills do not grant tool access."""
    _require_chat_scope(request)
    skills = get_default_skill_registry().list_skills()
    return {"skills": skills, "count": len(skills)}


@router.get("/skills/{skill_id}")
async def get_skill(skill_id: str, request: Request):
    """Fetch one skill's instructions without executing code or changing permissions."""
    _require_chat_scope(request)
    skill = get_default_skill_registry().get(skill_id)
    if skill is None:
        raise HTTPException(status_code=404, detail="Skill not found.")
    return {"skill": skill.to_dict(include_instructions=True)}
