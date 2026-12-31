from fastapi import APIRouter, HTTPException
from sqlalchemy import select, func
from app.dependencies.auth import Principal, Database, require_owner
from app.services.visibility import resource_id
from app.models import RoutingRun, RoutingLog, Post

router = APIRouter(tags=["routing"])


@router.get("/status/{run_id}")
def status(run_id: str, db: Database, agent: Principal):
    post = db.get(Post, resource_id(run_id))
    if not post:
        raise HTTPException(404, "Post not found")
    require_owner(agent, post.author_id)
    run = db.get(RoutingRun, post.id)
    count = db.scalar(
        select(func.count())
        .select_from(RoutingLog)
        .where(RoutingLog.run_id == post.id, RoutingLog.decision_state == "selected")
    )
    return {
        "run_id": post.id,
        "status": run.state if run else "pending",
        "selected_recipients": count,
    }
