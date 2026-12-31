"""Exercise credential boundaries and OAuth rotation without external calls."""

import json
import os
import sys
import time

import httpx
import pytest

from examples._shared import auth as credentials
from examples._shared import python_request as client
from examples.authentication.oauth.python import main as oauth


@pytest.mark.parametrize(
    "metadata",
    [
        {"scopes_supported": ["account:read"]},
        None,
        [],
        {},
        {"scopes_supported": "account:read"},
        {"scopes_supported": []},
        {"scopes_supported": ["read", "write"]},
        {"scopes_supported": [None]},
        {"scopes_supported": [""]},
        {"scopes_supported": ["read write"]},
        {"scopes_supported": ["read\n"]},
        {"scopes_supported": ['read"']},
        {"scopes_supported": ["read\\"]},
    ],
)
def test_scope_discovery_uses_only_one_published_permission(monkeypatch, metadata):
    calls = []

    def request(method, url, **kwargs):
        calls.append((method, url))
        assert kwargs["follow_redirects"] is False
        assert "Authorization" not in kwargs["headers"]
        return httpx.Response(
            200, request=httpx.Request(method, url), content=json.dumps(metadata)
        )

    monkeypatch.setattr(oauth.httpx, "request", request)
    if metadata == {"scopes_supported": ["account:read"]}:
        assert oauth.authorization_scope() == "account:read"
    else:
        with pytest.raises(ValueError):
            oauth.authorization_scope()
    assert calls == [
        (
            "GET",
            credentials.PRODUCTION_ORIGIN + "/.well-known/oauth-authorization-server",
        )
    ]


@pytest.mark.parametrize(
    "path,expected",
    [
        ("/callback?state=s&code=c", {"code": "c", "error": False}),
        ("/callback?state=s&error=access_denied", {"code": "", "error": True}),
        ("/wrong?state=s&code=c", None),
        ("http://[", None),
        ("/callback?state=wrong&code=c", None),
        ("/callback?state=s&state=s&code=c", None),
        ("/callback?state=s&code=c&code=c", None),
        ("/callback?state=s&code=", None),
        ("/callback?state=s&code=c&error=denied", None),
        ("/callback?state=s&error=e&error=e", None),
    ],
)
def test_callback_rejects_forgery_and_ambiguity(path, expected):
    assert oauth.callback_result(path, "s") == expected


@pytest.fixture
def token_file(monkeypatch, tmp_path):
    path = tmp_path / "oauth.json"
    monkeypatch.setattr(oauth, "TOKEN_FILE", path)
    monkeypatch.delenv("KLEARDATA_API_KEY", raising=False)
    monkeypatch.setenv("KLEARDATA_OAUTH_TOKEN_FILE", str(path))
    oauth.save_token(
        "synthetic-client",
        {
            "token_type": "Bearer",
            "access_token": "synthetic-access",
            "refresh_token": "synthetic-refresh",
            "expires_in": 3600,
        },
    )
    return path


def test_rotation_saves_both_tokens_privately(token_file):
    record = oauth.save_token(
        "synthetic-client",
        {
            "token_type": "bearer",
            "access_token": "rotated-access",
            "refresh_token": "rotated-refresh",
            "expires_in": 1200,
        },
    )
    assert credentials.read_oauth_record(token_file) == record
    assert record["access_token"] == "rotated-access"
    assert record["refresh_token"] == "rotated-refresh"
    assert os.stat(token_file).st_mode & 0o777 == 0o600
    assert list(token_file.parent.iterdir()) == [token_file]


@pytest.mark.parametrize(
    "data",
    [
        None,
        [],
        {},
        {
            "token_type": "Bearer",
            "access_token": "access",
            "refresh_token": "refresh",
            "expires_in": True,
        },
        {
            "token_type": "Bearer",
            "access_token": "bad\nheader",
            "refresh_token": "refresh",
            "expires_in": 3600,
        },
    ],
)
def test_bad_token_response_preserves_previous_pair(token_file, data):
    before = token_file.read_bytes()
    with pytest.raises(ValueError):
        oauth.save_token("synthetic-client", data)
    assert token_file.read_bytes() == before


def test_failed_atomic_replace_keeps_previous_pair(token_file, monkeypatch):
    before = token_file.read_bytes()

    def fail(*args):
        raise OSError("storage unavailable")

    monkeypatch.setattr(oauth.os, "replace", fail)
    with pytest.raises(OSError):
        oauth.save_token(
            "synthetic-client",
            {
                "token_type": "Bearer",
                "access_token": "new",
                "refresh_token": "new",
                "expires_in": 3600,
            },
        )
    assert token_file.read_bytes() == before
    assert list(token_file.parent.iterdir()) == [token_file]


@pytest.mark.parametrize(
    "case", ["valid", "expired", "foreign", "malformed", "conflict", "401"]
)
def test_recipe_uses_one_auth_source_without_refresh_or_retry(
    token_file, monkeypatch, capsys, case
):
    body = {"input": {"note_id": "synthetic-note"}, "max_credits": 8}
    request_file = token_file.parent / "request.json"
    request_file.write_text(json.dumps(body))
    record = credentials.read_oauth_record(token_file)
    if case == "expired":
        record["expires_at"] = time.time() - 1
    if case == "foreign":
        record["api_origin"] = "https://other.example.invalid"
    if case == "malformed":
        record["access_token"] = "bad\nheader"
    token_file.write_text(json.dumps(record))
    if case == "conflict":
        monkeypatch.setenv("KLEARDATA_API_KEY", "synthetic-key")
    monkeypatch.setattr(
        sys,
        "argv",
        ["example", "--input", str(request_file), "--idempotency-key", "original-key"],
    )
    calls = []

    def handler(request):
        calls.append(request)
        return httpx.Response(
            401 if case == "401" else 200,
            json={
                "data": [],
                "meta": {
                    "api_name": "social.xhs.note.comments",
                    "request_id": "synthetic-id",
                    "credits_charged": 8,
                },
            },
        )

    original = httpx.AsyncClient
    monkeypatch.setattr(
        client.httpx,
        "AsyncClient",
        lambda **kw: original(transport=httpx.MockTransport(handler), **kw),
    )
    expected = 0 if case == "valid" else 1
    assert client.run("comments") == expected
    assert len(calls) == (1 if case in {"valid", "401"} else 0)
    if calls:
        assert calls[0].headers["Authorization"] == "Bearer synthetic-access"
        assert calls[0].headers["Idempotency-Key"] == "original-key"
    assert "synthetic-access" not in capsys.readouterr().out


def test_refresh_is_form_encoded_and_never_retried(token_file, monkeypatch):
    calls = []

    def request(method, url, **kwargs):
        calls.append((method, url, kwargs))
        assert kwargs["follow_redirects"] is False
        assert kwargs["data"]["grant_type"] == "refresh_token"
        assert kwargs["data"]["resource"] == credentials.PRODUCTION_ORIGIN + "/mcp"
        return httpx.Response(
            400, request=httpx.Request(method, url), json={"error": "invalid_grant"}
        )

    monkeypatch.setattr(oauth.httpx, "request", request)
    before = token_file.read_bytes()
    with pytest.raises(httpx.HTTPStatusError):
        oauth.refresh(credentials.read_oauth_record(token_file))
    assert len(calls) == 1
    assert calls[0][:2] == ("POST", "https://api.kleardata.ai/token")
    assert token_file.read_bytes() == before


@pytest.mark.parametrize("mode", ["expired", "401"])
def test_usage_flow_rotates_once_and_prints_only_balances(
    token_file, monkeypatch, capsys, mode
):
    record = credentials.read_oauth_record(token_file)
    if mode == "expired":
        record["expires_at"] = 0
        token_file.write_text(json.dumps(record))
    calls = []
    usage_reads = 0

    def request(path, **kwargs):
        nonlocal usage_reads
        calls.append(path)
        if path == "/token":
            assert kwargs["form"] is True
            assert kwargs["data"]["refresh_token"] == "synthetic-refresh"
            return {
                "token_type": "Bearer",
                "access_token": "rotated-access",
                "refresh_token": "rotated-refresh",
                "expires_in": 3600,
            }
        assert path == "/v1/usage"
        usage_reads += 1
        if mode == "401" and usage_reads == 1:
            response = httpx.Response(
                401, request=httpx.Request("GET", oauth.BASE + path)
            )
            response.raise_for_status()
        assert kwargs["token"] == "rotated-access"
        return {
            "balance": 100,
            "wallet_balance": 105,
            "reserved_balance": 5,
            "refund_holds": 0,
        }

    monkeypatch.setattr(oauth, "request", request)
    oauth.main()
    assert calls.count("/token") == 1
    assert usage_reads == (2 if mode == "401" else 1)
    output = capsys.readouterr()
    assert json.loads(output.out) == {
        "balance": 100,
        "wallet_balance": 105,
        "reserved_balance": 5,
        "refund_holds": 0,
    }
    assert "access" not in output.out + output.err
    assert (
        credentials.read_oauth_record(token_file)["refresh_token"] == "rotated-refresh"
    )
