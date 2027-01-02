"""Authorization code flow with per-browser, single-use Redis state."""

import json
import os
from secrets import token_urlsafe
from urllib.parse import urlsplit

from authlib.integrations.starlette_client import OAuth
from fastapi import APIRouter, Depends, HTTPException, Request, Response
from fastapi.responses import RedirectResponse
from starlette.concurrency import run_in_threadpool

from app.api.v1.endpoints.workspace import Store, browser, establish, PATH
from app.dependencies.auth import digest
from app.services.operators import identity_key, organization_required

router = APIRouter(prefix="/workspace/oidc")
FLOW = "relay_login"
CALLBACK = PATH + "/oidc/callback"


def configuration():
    issuer, client_id, secret, redirect = [
        os.getenv("OIDC_" + field, "")
        for field in ("ISSUER", "CLIENT_ID", "CLIENT_SECRET", "REDIRECT_URI")
    ]
    if not organization_required() and not any([issuer, client_id, secret, redirect]):
        return None
    for value in (issuer, redirect):
        url = urlsplit(value)
        if (
            url.scheme != "https"
            or not url.hostname
            or url.username
            or url.query
            or url.fragment
        ):
            raise ValueError("OIDC requires HTTPS issuer and callback URLs")
    if not client_id or not secret or urlsplit(redirect).path != CALLBACK:
        raise ValueError("Incomplete OIDC configuration or incorrect callback path")
    return issuer, client_id, secret, redirect


async def provider():
    issuer, client_id, secret, redirect = configuration()
    remote = OAuth().register(
        "organization",
        client_id=client_id,
        client_secret=secret,
        server_metadata_url=issuer.rstrip("/") + "/.well-known/openid-configuration",
        client_kwargs={
            "scope": "openid",
            "code_challenge_method": "S256",
            "timeout": 6,
        },
    )
    metadata = await remote.load_server_metadata()
    if metadata["issuer"] != issuer or not all(
        urlsplit(metadata[k]).scheme == "https"
        for k in ("authorization_endpoint", "token_endpoint", "jwks_uri")
    ):
        raise ValueError("Invalid organization metadata")
    return remote, issuer, redirect


@router.get("/options", dependencies=[Depends(browser)])
def options():
    return {"enabled": bool(configuration()), "required": organization_required()}


def flow_key(cookie, state):
    return "relay:oidc:" + digest(json.dumps([cookie, state]))


@router.post("/start", dependencies=[Depends(browser)])
async def start(response: Response, client: Store):
    if not configuration():
        raise HTTPException(404, "Organization sign-in disabled")
    try:
        remote, issuer, redirect = await provider()
        params = await remote.create_authorization_url(redirect)
    except Exception:
        raise HTTPException(503, "Organization sign-in unavailable") from None
    cookie = token_urlsafe(32)
    key = flow_key(cookie, params["state"])
    record = json.dumps([issuer, params["nonce"], params["code_verifier"]])
    await run_in_threadpool(client.setex, key, 300, record)
    response.set_cookie(
        FLOW,
        cookie,
        path=CALLBACK,
        secure=True,
        httponly=True,
        samesite="lax",
        max_age=300,
    )
    return {"url": params["url"]}


def finish(path):
    response = RedirectResponse(
        path,
        status_code=303,
        headers={"Cache-Control": "no-store", "Referrer-Policy": "no-referrer"},
    )
    response.delete_cookie(
        FLOW, path=CALLBACK, secure=True, httponly=True, samesite="lax"
    )
    return response


@router.get("/callback")
async def callback(request: Request, client: Store, state: str = "", code: str = ""):
    cookie = request.cookies.get(FLOW)
    failure = finish("/sign-in?organization=failed")
    if not cookie or not state or not code or not configuration():
        return failure
    record = await run_in_threadpool(client.getdel, flow_key(cookie, state))
    if not record:
        return failure
    expected, nonce, verifier = json.loads(record)
    if expected != os.environ["OIDC_ISSUER"]:
        return failure
    try:
        remote, issuer, redirect = await provider()
        token = await remote.fetch_access_token(
            redirect_uri=redirect, code=code, code_verifier=verifier
        )
        claims = await remote.parse_id_token(token, nonce=nonce, leeway=30)
        if (
            not claims
            or claims["iss"] != issuer
            or not claims.get("sub")
            or claims.get("nonce") != nonce
        ):
            return failure
    except Exception:
        # Provider errors may contain authorization codes or identity claims.
        return failure
    raw = await run_in_threadpool(client.get, identity_key(issuer, claims["sub"]))
    if not raw:
        return finish("/sign-in?organization=unassigned")
    response = finish("/workspace")
    await run_in_threadpool(establish, request, response, client, raw)
    return response
