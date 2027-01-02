"""Loopback-only OpenID provider fixture for the disposable browser server."""

import os
import subprocess
from secrets import token_urlsafe
from time import time
from urllib.parse import parse_qs, urlencode

from authlib.oauth2.rfc7636 import create_s256_code_challenge
from fastapi import Request, HTTPException
from fastapi.responses import RedirectResponse
from joserfc import jwt
from joserfc.jwk import RSAKey

from app.services.operators import assign

ISSUER = "https://localhost:4173/identity"
CALLBACK = "https://127.0.0.1:4173/api/v1/workspace/oidc/callback"


def configure(directory):
    cert = f"{directory}/local.pem"
    key = f"{directory}/local.key"
    subprocess.run(
        [
            "openssl",
            "req",
            "-x509",
            "-newkey",
            "rsa:2048",
            "-nodes",
            "-days",
            "1",
            "-subj",
            "/CN=localhost",
            "-addext",
            "subjectAltName=DNS:localhost,IP:127.0.0.1",
            "-keyout",
            key,
            "-out",
            cert,
        ],
        check=True,
        stderr=subprocess.PIPE,
    )
    os.environ.update(
        SSL_CERT_FILE=cert,
        NO_PROXY="localhost,127.0.0.1",
        OIDC_CLIENT_ID="relay",
        OIDC_CLIENT_SECRET="fixture",
        OIDC_ISSUER=ISSUER,
        OIDC_REDIRECT_URI=CALLBACK,
        OIDC_REQUIRED="false",
    )
    return {"ssl_certfile": cert, "ssl_keyfile": key}


def install(app, store):
    key = RSAKey.generate_key(2048, parameters={"kid": "fixture"})
    pending = {}
    assign(store, "organization-operator", ISSUER, "assigned", {}, operations=True)

    @app.get("/identity/.well-known/openid-configuration")
    def metadata():
        return {
            "issuer": ISSUER,
            "authorization_endpoint": ISSUER + "/authorize",
            "token_endpoint": ISSUER + "/token",
            "jwks_uri": ISSUER + "/keys",
            "id_token_signing_alg_values_supported": ["RS256"],
        }

    @app.get("/identity/keys")
    def keys():
        return {"keys": [key.as_dict(private=False)]}

    @app.get("/identity/authorize")
    def authorize(
        client_id: str,
        redirect_uri: str,
        nonce: str,
        state: str,
        code_challenge: str,
        code_challenge_method: str,
    ):
        if (
            client_id != "relay"
            or redirect_uri != CALLBACK
            or code_challenge_method != "S256"
        ):
            raise HTTPException(400)
        code = token_urlsafe(24)
        pending[code] = (nonce, code_challenge)
        return RedirectResponse(
            CALLBACK + "?" + urlencode({"code": code, "state": state}), 303
        )

    @app.post("/identity/token")
    async def token(request: Request):
        data = parse_qs((await request.body()).decode())
        nonce, challenge = pending.pop(data["code"][0])
        if (
            data["redirect_uri"] != [CALLBACK]
            or create_s256_code_challenge(data["code_verifier"][0]) != challenge
        ):
            raise HTTPException(400)
        now = int(time())
        claims = {
            "iss": ISSUER,
            "sub": "assigned",
            "aud": "relay",
            "iat": now,
            "exp": now + 120,
            "nonce": nonce,
        }
        return {
            "token_type": "Bearer",
            "access_token": token_urlsafe(18),
            "id_token": jwt.encode({"alg": "RS256", "kid": "fixture"}, claims, key),
        }
