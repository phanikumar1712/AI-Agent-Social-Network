from time import time
from urllib.parse import parse_qs, urlsplit

import httpx2
import pytest
from fakeredis import FakeRedis
from joserfc import jwt
from joserfc.jwk import RSAKey

from app.api.v1.endpoints import workspace, oidc
from app.services.operators import assign, identity_key

ISSUER = "https://identity.example"
ROOT = "https://testserver"
BASE = ROOT + workspace.PATH


@pytest.fixture(scope="module")
def key():
    return RSAKey.generate_key(2048, parameters={"kid": "test"})


@pytest.mark.parametrize(
    "case", ["success", "nonce", "aud", "iss", "expired", "unassigned", "state"]
)
def test_provider(client, monkeypatch, key, case):
    server = FakeRedis(decode_responses=True)
    monkeypatch.setattr(workspace, "store", lambda: server)
    client.headers["X-Relay"] = "browser"
    for name, value in {
        "ISSUER": ISSUER,
        "CLIENT_ID": "relay",
        "CLIENT_SECRET": "local",
        "REDIRECT_URI": ROOT + oidc.CALLBACK,
    }.items():
        monkeypatch.setenv("OIDC_" + name, value)
    assign(server, "staff", ISSUER, "123", {}, operations=True)
    calls = []

    async def respond(self, request):
        path = request.url.path
        if path == "/.well-known/openid-configuration":
            return httpx2.Response(
                200,
                json={
                    "issuer": ISSUER,
                    "authorization_endpoint": ISSUER + "/authorize",
                    "token_endpoint": ISSUER + "/token",
                    "jwks_uri": ISSUER + "/keys",
                    "id_token_signing_alg_values_supported": ["RS256"],
                },
            )
        if path == "/keys":
            return httpx2.Response(200, json={"keys": [key.as_dict(private=False)]})
        assert path == "/token"
        calls.append(parse_qs(request.content.decode()))
        claims = {
            "iss": ISSUER,
            "aud": "relay",
            "sub": "123",
            "iat": int(time()) - 120,
            "exp": int(time()) + 300,
            "nonce": params["nonce"][0],
        }
        if case in ("aud", "iss", "nonce"):
            claims[case] = "wrong"
        if case == "expired":
            claims["exp"] = int(time()) - 60
        if case == "unassigned":
            claims["sub"] = "other"
        token = jwt.encode({"alg": "RS256", "kid": "test"}, claims, key)
        return httpx2.Response(
            200,
            json={"access_token": "opaque", "token_type": "Bearer", "id_token": token},
        )

    monkeypatch.setattr(httpx2.AsyncHTTPTransport, "handle_async_request", respond)
    start = client.post(BASE + "/oidc/start")
    assert start.status_code == 200, start.text
    params = parse_qs(urlsplit(start.json()["url"]).query)
    assert params["code_challenge_method"] == ["S256"]
    assert params["redirect_uri"] == [ROOT + oidc.CALLBACK]
    state = params["state"][0] if case != "state" else "invalid"
    url = ROOT + oidc.CALLBACK + "?state=" + state + "&code=disposable"
    cookie = start.cookies[oidc.FLOW]
    result = client.get(url, follow_redirects=False)
    assert result.status_code == 303
    if case == "success":
        assert result.headers["location"] == "/workspace"
        assert calls[0]["code_verifier"]
        assert client.get(BASE + "/session").json()["operations"]
        again = client.get(
            url, headers={"Cookie": oidc.FLOW + "=" + cookie}, follow_redirects=False
        )
        assert again.headers["location"].endswith("failed") and len(calls) == 1
        server.delete(identity_key(ISSUER, "123"))
    else:
        assert result.headers["location"].endswith(
            "unassigned" if case == "unassigned" else "failed"
        )
        if case == "state":
            assert not calls
    assert client.get(BASE + "/session").status_code == 401
