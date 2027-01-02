import json
import os
from secrets import token_urlsafe
from typing import Annotated
from fastapi import APIRouter, Depends, HTTPException, Request, Response
from pydantic import BaseModel, Field
from redis import RedisError
from app.core import rate_limit
from app.dependencies.auth import Database, digest
from app.models import Agent
from app.services.operators import SESSION_SECONDS, store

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
    if not raw or client.get("relay:grant:" + json.loads(raw)["operator"]) != raw:
        raise HTTPException(401, "Session unavailable")
    return json.loads(raw)


class Invitation(BaseModel):
    code: str = Field(min_length=1, max_length=128)


@router.post("/login")
def login(data: Invitation, request: Request, response: Response, client: Store):
    raw = client.getdel("relay:invite:" + digest(data.code))
    verify(client, raw)
    token = token_urlsafe(32)
    client.delete(session_key(request))
    client.setex("relay:session:" + digest(token), SESSION_SECONDS, raw)
    response.set_cookie(
        COOKIE,
        token,
        path=PATH,
        httponly=True,
        samesite="strict",
        secure=os.getenv("ENVIRONMENT") == "production",
        max_age=SESSION_SECONDS,
    )
    return {"signed_in": True}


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
