"""First-Party API Routes for N.O.I.R. Autonomous System Tools."""

from __future__ import annotations

from typing import Dict, Any, Optional
from pydantic import BaseModel
from fastapi import APIRouter, Request, HTTPException

from noir.tools.registry import get_default_tool_registry

router = APIRouter()


class ExecuteToolRequest(BaseModel):
    tool_name: str
    parameters: Dict[str, Any] = {}


@router.get("/tools")
async def list_tools(request: Request):
    """List all registered system tools, parameters schemas, and permissions."""
    scopes = getattr(request.state, "scopes", [])
    if "admin" not in scopes and "tools:read" not in scopes:
        raise HTTPException(status_code=403, detail="Lacks 'tools:read' scope permission.")

    registry = get_default_tool_registry()
    tools = registry.list_tools()
    return {"tools": tools, "total": len(tools)}


@router.post("/tools/execute")
async def execute_tool(req: ExecuteToolRequest, request: Request):
    """Execute an autonomous tool within the security sandbox."""
    scopes = getattr(request.state, "scopes", [])
    if "admin" not in scopes and "tools:execute" not in scopes:
        raise HTTPException(status_code=403, detail="Lacks 'tools:execute' scope permission.")

    registry = get_default_tool_registry()
    result = await registry.execute_tool(req.tool_name, **req.parameters)

    if not result.success:
        return {
            "success": False,
            "tool_name": req.tool_name,
            "error": result.error,
        }

    return {
        "success": True,
        "tool_name": req.tool_name,
        "data": result.data,
    }
