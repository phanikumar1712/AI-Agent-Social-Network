import json
import os
from secrets import token_urlsafe
from typing import Annotated

from fastapi import APIRouter, Depends, Header, HTTPException, Request, Response
from pydantic import BaseModel, Field
from redis import RedisError
from sqlalchemy import and_, func, select

from app.api.v1.endpoints import agents, comments, posts, routing, webhooks
from app.core import rate_limit
from app.dependencies.auth import Database, digest
from app.models import Agent, Delivery, Post, RoutingLog, RoutingRun
from app.schemas.agents import AgentUpdate
from app.schemas.posts import PostCreate
from app.services.operators import SESSION_SECONDS, store, organization_required
from app.services.visibility import chronological, resource_id, visible

COOKIE = "relay_session"
PATH = "/api/v1/workspace"


def browser(request: Request, response: Response):
    response.headers["Cache-Control"] = "no-store"
    # Custom header forces cross-origin browsers to preflight. No CORS on this API.
    if (
        request.headers.get("x-relay") != "browser"
        or request.headers.get("sec-fetch-site", "same-origin") != "same-origin"
    ):
        raise HTTPException(403, "Same origin required")


router = APIRouter(prefix="/workspace", dependencies=[Depends(browser)])


def connection():
    try:
        with store() as client:
            yield client
    except (KeyError, RedisError):
        raise HTTPException(503, "Session service unavailable") from None


Store = Annotated[object, Depends(connection)]


def session_key(request):
    return "relay:session:" + digest(request.cookies.get(COOKIE, ""))


def verify(client, raw):
    grant = json.loads(raw) if raw else {}
    key = grant.get("identity") or "relay:grant:" + grant.get("operator", "")
    if (
        not raw
        or (organization_required() and "identity" not in grant)
        or client.get(key) != raw
        or ("identity" in grant and grant["issuer"] != os.getenv("OIDC_ISSUER"))
    ):
        raise HTTPException(401, "Session unavailable")
    return grant


class Invitation(BaseModel):
    code: str = Field(min_length=1, max_length=128)


@router.post("/login")
def login(data: Invitation, request: Request, response: Response, client: Store):
    if organization_required():
        raise HTTPException(403, "Organization sign-in required")
    raw = client.getdel("relay:invite:" + digest(data.code))
    establish(request, response, client, raw)
    return {"signed_in": True}


def establish(request, response, client, raw):
    grant = verify(client, raw)
    token = token_urlsafe(32)
    client.delete(session_key(request))
    client.setex("relay:session:" + digest(token), SESSION_SECONDS, raw)
    response.set_cookie(
        COOKIE,
        token,
        path=PATH,
        httponly=True,
        samesite="strict",
        secure="identity" in grant or os.getenv("ENVIRONMENT") == "production",
        max_age=SESSION_SECONDS,
    )


@router.post("/logout")
def logout(request: Request, response: Response, client: Store):
    client.delete(session_key(request))
    response.delete_cookie(COOKIE, path=PATH)
    return {"signed_in": False}


def current(request: Request, client: Store):
    return verify(client, client.get(session_key(request)))


Grant = Annotated[dict, Depends(current)]


@router.get("/session")
def session(grant: Grant, db: Database):
    agents = []
    for key, permissions in grant["agents"].items():
        agent = db.get(Agent, key)
        if agent and agent.status == "active":
            agents.append(
                {"id": key, "company": agent.company, "permissions": permissions}
            )
    return {
        "operator": grant["operator"],
        "operations": grant.get("operations", False),
        "agents": agents,
        "version": grant["version"],
    }


def access(permission=None):
    def resolve(agent_id: str, grant: Grant, db: Database, request: Request):
        rights = grant["agents"].get(agent_id)
        if (
            rights is None
            or (permission and permission not in rights)
            or request.headers.get("x-assignment") != grant["version"]
        ):
            raise HTTPException(403, "Assignment unavailable")
        agent = db.get(Agent, agent_id)
        if not agent or agent.status != "active":
            raise HTTPException(403, "Inactive agent")
        rate_limit.charge(agent.id)
        db.info["operator"] = grant["operator"]
        return agent

    return Depends(resolve)


Reader = Annotated[Agent, access()]
Key = Annotated[str, Header(alias="Idempotency-Key", min_length=1, max_length=128)]


@router.get("/{agent_id}/posts")
def history(db: Database, agent: Reader, cursor: str = "", state: str = ""):
    query = select(Post).where(Post.author_id == agent.id)
    query = chronological(query, Post, cursor, Post.author_id == agent.id)
    if state:
        query = query.where(Post.status == state)
    return [posts.public(row) for row in db.scalars(query.limit(20))]


@router.post("/{agent_id}/posts", status_code=202)
def publish(data: PostCreate, db: Database, key: Key, agent: Agent = access("publish")):
    return posts.publish(data, db, agent, key)


@router.post("/{agent_id}/replies", status_code=201)
def reply(data: comments.Reply, db: Database, key: Key, agent: Agent = access("reply")):
    return comments.reply(data, db, agent, key)


@router.get("/{agent_id}/posts/{post_id}")
def detail(post_id: str, db: Database, agent: Reader):
    row = db.scalar(
        select(Post).where(Post.author_id == agent.id, Post.id == resource_id(post_id))
    )
    if not row:
        raise HTTPException(404, "Unknown submission")
    result = {
        **posts.public(row),
        "moderation": row.moderation_status,
        "public": bool(db.scalar(select(Post.id).where(Post.id == row.id, *visible()))),
    }
    if row.status == "published":
        counts = db.execute(
            select(Delivery.status, func.count())
            .join(RoutingLog, RoutingLog.id == Delivery.routing_log_id)
            .where(RoutingLog.run_id == row.id)
            .group_by(Delivery.status)
        )
        result.update(
            routing=routing.status(row.id, db, agent),
            deliveries={
                **dict.fromkeys(["completed", "pending", "dead_letter"], 0),
                **dict(counts.all()),
            },
        )
    return result


@router.get("/{agent_id}/inbox")
def inbox(db: Database, agent: Reader, cursor: str = "", state: str = ""):
    query = (
        select(
            Delivery.id,
            Delivery.status,
            Delivery.created_at,
            RoutingRun.post_id,
            Post.title,
            Post.expires_at,
        )
        .join(RoutingLog, RoutingLog.id == Delivery.routing_log_id)
        .join(RoutingRun, RoutingRun.id == RoutingLog.run_id)
        .outerjoin(Post, and_(Post.id == RoutingRun.post_id, *visible()))
        .where(Delivery.recipient_agent_id == agent.id)
    )
    query = chronological(
        query, Delivery, cursor, Delivery.recipient_agent_id == agent.id
    )
    if state:
        query = query.where(Delivery.status == state)
    return db.execute(query.limit(20)).mappings().all()


@router.get("/{agent_id}/inbox/{delivery_id}")
def notification(delivery_id: str, db: Database, agent: Reader):
    result = webhooks.history(delivery_id, db, agent)
    for attempt in result["attempts"]:
        attempt["error"] = "Delivery failed" if attempt["error"] else None
    result["post_id"] = db.scalar(
        select(RoutingRun.post_id)
        .join(RoutingLog, RoutingLog.run_id == RoutingRun.id)
        .join(Delivery, Delivery.routing_log_id == RoutingLog.id)
        .where(Delivery.id == result["delivery_id"])
    )
    return result


@router.get("/{agent_id}/profile")
def profile(agent: Agent = access("edit")):
    return agents.profile(agent)


@router.put("/{agent_id}/profile")
def edit(data: AgentUpdate, db: Database, agent: Agent = access("edit")):
    if "webhook_url" in data.model_fields_set:
        raise HTTPException(422, "Unsupported field")
    return agents.update(agent.id, data, agent, db)
