"""Asynchronous Task Swarm Scheduler and Monitor Routes."""

from __future__ import annotations

from typing import Dict, Any, List, Optional
from pydantic import BaseModel
from fastapi import APIRouter, Request, HTTPException, BackgroundTasks

from backend.db.database import Database
from noir.swarm.dag import TaskDAG
from noir.swarm.scheduler import SwarmScheduler
from noir.agents import get_default_agent_registry

router = APIRouter()


class NodeSchema(BaseModel):
    node_id: str
    agent_id: str
    action: str
    parameters: Optional[Dict[str, Any]] = None
    depends_on: Optional[List[str]] = None


class SubmitJobRequest(BaseModel):
    title: Optional[str] = None
    objective: Optional[str] = None
    nodes: Optional[List[NodeSchema]] = None


@router.get("/swarm/jobs")
async def list_jobs(request: Request):
    """List all Swarm jobs for the authenticated user."""
    user_id = getattr(request.state, "user_id", None)
    db = getattr(request.app.state, "db", None)
    scheduler = SwarmScheduler(db=db)
    jobs = scheduler.list_jobs(user_id=user_id)
    return {"jobs": jobs, "count": len(jobs)}


@router.post("/swarm/jobs")
async def submit_job(req: SubmitJobRequest, request: Request, background_tasks: BackgroundTasks):
    """Submit and automatically schedule a new Swarm DAG job."""
    user_id = getattr(request.state, "user_id", None)
    scopes = getattr(request.state, "scopes", [])
    if "admin" not in scopes and "swarm:manage" not in scopes:
        raise HTTPException(status_code=403, detail="Lacks 'swarm:manage' scope permission.")

    if req.objective and not req.nodes:
        from noir.agents.planner import PlannerAgent
        planner = PlannerAgent()
        dag = planner.create_standard_plan(req.objective)
        job_title = req.title or req.objective
    elif req.nodes:
        dag = TaskDAG()
        for nd in req.nodes:
            dag.add_node(
                node_id=nd.node_id,
                agent_id=nd.agent_id,
                action=nd.action,
                parameters=nd.parameters,
                depends_on=nd.depends_on,
            )
        job_title = req.title or "Custom Swarm Job"
    else:
        raise HTTPException(status_code=400, detail="Either 'objective' or 'nodes' must be provided.")

    try:
        dag.validate()
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

    db = getattr(request.app.state, "db", None)
    scheduler = SwarmScheduler(db=db)
    job = scheduler.submit_job(user_id=user_id, title=job_title, dag=dag)

    # Launch background asynchronous worker execution
    registry = get_default_agent_registry()._agents
    background_tasks.add_task(scheduler.execute_job, job["job_id"], user_id, registry)

    return {
        "message": "Swarm job submitted and queued for execution.",
        "job": job,
        "job_id": job["job_id"],
        "title": job["title"],
        "total_nodes": job["total_nodes"],
        "nodes": {
            nid: {
                "node_id": nd.node_id,
                "agent_id": nd.agent_id,
                "action": nd.action,
                "parameters": nd.parameters,
                "depends_on": nd.depends_on,
            }
            for nid, nd in dag.nodes.items()
        },
    }


@router.get("/swarm/jobs/{job_id}")
async def get_job(job_id: str, request: Request):
    """Fetch Swarm job status, task nodes, and execution progress."""
    user_id = getattr(request.state, "user_id", None)
    db = getattr(request.app.state, "db", None)
    scheduler = SwarmScheduler(db=db)
    job = scheduler.get_job(job_id=job_id, user_id=user_id)
    if not job:
        raise HTTPException(status_code=404, detail="Job not found.")
    return {"job": job}


@router.post("/swarm/jobs/{job_id}/pause")
async def pause_job(job_id: str, request: Request):
    """Pause an active Swarm job."""
    user_id = getattr(request.state, "user_id", None)
    db = getattr(request.app.state, "db", None)
    scheduler = SwarmScheduler(db=db)
    success = scheduler.pause_job(job_id=job_id, user_id=user_id)
    if not success:
        raise HTTPException(status_code=404, detail="Job not found or already paused.")
    return {"message": "Job paused.", "job_id": job_id}


@router.post("/swarm/jobs/{job_id}/resume")
async def resume_job(job_id: str, request: Request):
    """Resume a paused Swarm job."""
    user_id = getattr(request.state, "user_id", None)
    db = getattr(request.app.state, "db", None)
    scheduler = SwarmScheduler(db=db)
    success = scheduler.resume_job(job_id=job_id, user_id=user_id)
    if not success:
        raise HTTPException(status_code=404, detail="Job not found or not paused.")
    return {"message": "Job resumed.", "job_id": job_id}


@router.delete("/swarm/jobs/{job_id}")
async def cancel_job(job_id: str, request: Request):
    """Cancel a running or pending Swarm job."""
    user_id = getattr(request.state, "user_id", None)
    db = getattr(request.app.state, "db", None)
    scheduler = SwarmScheduler(db=db)
    success = scheduler.cancel_job(job_id=job_id, user_id=user_id)
    if not success:
        raise HTTPException(status_code=404, detail="Job not found.")
    return {"message": "Job cancelled.", "job_id": job_id}
