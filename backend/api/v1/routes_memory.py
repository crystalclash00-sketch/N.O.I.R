"""Persistent Memory Fact & Semantic Search Routes."""

from __future__ import annotations

from typing import Optional
from pydantic import BaseModel
from fastapi import APIRouter, Request, HTTPException

from noir.memory.store import MemoryStore

router = APIRouter()


class CreateFactRequest(BaseModel):
    content: str
    category: str = "preference"
    source: str = "user_input"
    confidence: float = 1.0


class MemorySearchRequest(BaseModel):
    query: str
    top_k: int = 5
    threshold: float = 0.2


@router.get("/memory/facts")
async def list_facts(request: Request, category: Optional[str] = None):
    """List persistent memory facts for the authenticated user."""
    user_id = getattr(request.state, "user_id", None)
    db = getattr(request.app.state, "db", None)
    store = MemoryStore(db=db)
    facts = store.list_facts(user_id=user_id, category=category)
    return {"facts": facts, "count": len(facts)}


@router.post("/memory/facts")
async def add_fact(req: CreateFactRequest, request: Request):
    """Store a persistent memory fact and index its vector embedding."""
    user_id = getattr(request.state, "user_id", None)
    scopes = getattr(request.state, "scopes", [])
    if "admin" not in scopes and "memory:write" not in scopes:
        raise HTTPException(status_code=403, detail="Lacks 'memory:write' scope permission.")

    db = getattr(request.app.state, "db", None)
    store = MemoryStore(db=db)
    fact = store.add_fact(
        user_id=user_id,
        content=req.content,
        category=req.category,
        source=req.source,
        confidence=req.confidence,
    )
    return {"message": "Memory fact persisted and indexed successfully.", "fact": fact}


@router.delete("/memory/facts/{fact_id}")
async def delete_fact(fact_id: str, request: Request):
    """Permanently delete a memory fact."""
    user_id = getattr(request.state, "user_id", None)
    scopes = getattr(request.state, "scopes", [])
    if "admin" not in scopes and "memory:write" not in scopes:
        raise HTTPException(status_code=403, detail="Lacks 'memory:write' scope permission.")

    db = getattr(request.app.state, "db", None)
    store = MemoryStore(db=db)
    deleted = store.delete_fact(fact_id=fact_id, user_id=user_id)
    if not deleted:
        raise HTTPException(status_code=404, detail="Fact not found or already deleted.")
    return {"message": "Memory fact deleted successfully.", "fact_id": fact_id}


@router.post("/memory/search")
async def search_memory(req: MemorySearchRequest, request: Request):
    """Perform semantic vector similarity search over persistent memory."""
    user_id = getattr(request.state, "user_id", None)
    scopes = getattr(request.state, "scopes", [])
    if "admin" not in scopes and "memory:read" not in scopes:
        raise HTTPException(status_code=403, detail="Lacks 'memory:read' scope permission.")

    db = getattr(request.app.state, "db", None)
    store = MemoryStore(db=db)
    results = store.search_facts(
        query=req.query,
        user_id=user_id,
        top_k=req.top_k,
        threshold=req.threshold,
    )
    return {"query": req.query, "matches": results, "count": len(results)}
