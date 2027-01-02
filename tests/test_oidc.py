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
    "case",
    [
        "success",
        "nonce",
        "aud",
        "iss",
        "expired",
        "unassigned",
        "state",
        "bad_metadata",
        "provider_down",
        "changed_issuer",
        "missing_token",
        "wrong_browser",
        "wrong_key",
        "missing_subject",
    ],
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
    monkeypatch.setenv("OIDC_REQUIRED", "true")
    assert client.get(BASE + "/oidc/options").json() == {
        "enabled": True,
        "required": True,
    }
    assign(server, "staff", ISSUER, "123", {}, operations=True)
    calls = []

    async def respond(self, request):
        path = request.url.path
        if path == "/.well-known/openid-configuration":
            if case == "provider_down":
                return httpx2.Response(503)
            return httpx2.Response(
                200,
                json={
                    "issuer": ISSUER,
                    "authorization_endpoint": ISSUER + "/authorize",
                    "token_endpoint": "http://identity.example/token"
                    if case == "bad_metadata"
                    else ISSUER + "/token",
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
        if case == "missing_subject":
            del claims["sub"]
        if case == "missing_token":
            return httpx2.Response(
                200, json={"access_token": "opaque", "token_type": "Bearer"}
            )
        signing = RSAKey.generate_key(2048) if case == "wrong_key" else key
        token = jwt.encode({"alg": "RS256", "kid": "test"}, claims, signing)
        return httpx2.Response(
            200,
            json={"access_token": "opaque", "token_type": "Bearer", "id_token": token},
        )

    monkeypatch.setattr(httpx2.AsyncHTTPTransport, "handle_async_request", respond)
    start = client.post(BASE + "/oidc/start")
    if case in {"provider_down", "bad_metadata"}:
        assert start.status_code == 503 and "local" not in start.text
        assert not calls
        return
    assert start.status_code == 200, start.text
    params = parse_qs(urlsplit(start.json()["url"]).query)
    assert params["code_challenge_method"] == ["S256"]
    assert params["redirect_uri"] == [ROOT + oidc.CALLBACK]
    state = params["state"][0] if case != "state" else "invalid"
    url = ROOT + oidc.CALLBACK + "?state=" + state + "&code=disposable"
    cookie = start.cookies[oidc.FLOW]
    if case == "wrong_browser":
        client.cookies.clear()
    if case == "changed_issuer":
        monkeypatch.setenv("OIDC_ISSUER", "https://new.example")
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
        if case in {"state", "wrong_browser", "changed_issuer"}:
            assert not calls
    assert client.get(BASE + "/session").status_code == 401


def test_disabled_and_invalid_configuration(client, monkeypatch):
    server = FakeRedis(decode_responses=True)
    monkeypatch.setattr(workspace, "store", lambda: server)
    client.headers["X-Relay"] = "browser"
    for field in ("ISSUER", "CLIENT_ID", "CLIENT_SECRET", "REDIRECT_URI", "REQUIRED"):
        monkeypatch.delenv("OIDC_" + field, raising=False)
    assert client.get(BASE + "/oidc/options").json() == {
        "enabled": False,
        "required": False,
    }
    assert client.post(BASE + "/oidc/start").status_code == 404
    assert (
        client.get(ROOT + oidc.CALLBACK, follow_redirects=False)
        .headers["location"]
        .endswith("failed")
    )
    monkeypatch.setenv("OIDC_REQUIRED", "invalid")
    with pytest.raises(ValueError, match="true or false"):
        oidc.configuration()
    monkeypatch.setenv("OIDC_REQUIRED", "true")
    with pytest.raises(ValueError, match="HTTPS"):
        oidc.configuration()
    monkeypatch.setenv("OIDC_ISSUER", ISSUER)
    monkeypatch.setenv("OIDC_REDIRECT_URI", ROOT + "/incorrect")
    with pytest.raises(ValueError, match="callback path"):
        oidc.configuration()
