"""Check the public comments example through its CLI and HTTP boundary."""

from __future__ import annotations

import json
import sys
from functools import partial
from pathlib import Path

import httpx
import pytest

from examples.xiaohongshu._shared import python_request
from examples.xiaohongshu.note_comments.python import main as example

ROOT = Path(__file__).resolve().parents[1] / "examples/xiaohongshu/note_comments"
HTTP_CASES = json.loads(
    (Path(__file__).parent / "fixtures/note_comments_http_cases.json").read_text()
)


@pytest.fixture
def invocation(monkeypatch, tmp_path):
    body = json.loads((ROOT / "request.example.json").read_text())
    body["input"]["note_id"] = "synthetic-note-1"
    path = tmp_path / "request.json"
    path.write_text(json.dumps(body))
    monkeypatch.setenv("KLEARDATA_API_KEY", "synthetic-key")
    monkeypatch.setenv("KLEARDATA_BASE_URL", "https://api.kleardata.ai")
    monkeypatch.setattr(
        sys,
        "argv",
        ["example", "--input", str(path), "--idempotency-key", "synthetic-page-1"],
    )
    return path, body


@pytest.fixture
def transport(monkeypatch):
    replies, requests = [], []

    def handler(request):
        requests.append(request)
        reply = replies.pop(0)
        if isinstance(reply, Exception):
            raise reply
        return reply

    monkeypatch.setattr(
        python_request.httpx,
        "AsyncClient",
        partial(httpx.AsyncClient, transport=httpx.MockTransport(handler)),
    )
    return replies, requests


@pytest.mark.parametrize("empty", [False, True], ids=["comments", "valid-empty-page"])
def test_one_page_preserves_response_and_explicit_request(
    invocation, transport, capsys, empty
):
    replies, requests = transport
    payload = json.loads((ROOT / "response.example.json").read_text())
    if empty:
        payload["data"]["data"]["comments"] = []
    replies.append(httpx.Response(200, json=payload))

    assert example.main() == 0

    output = capsys.readouterr()
    assert json.loads(output.out) == payload
    assert output.err == ""
    assert len(requests) == 1
    request = requests[0]
    assert request.method == "POST"
    assert (
        str(request.url)
        == "https://api.kleardata.ai" + "/v1/native/social/xhs/notes/comments"
    )
    assert request.headers["Authorization"] == "Bearer synthetic-key"
    assert request.headers["Idempotency-Key"] == "synthetic-page-1"
    assert json.loads(request.content) == invocation[1]


@pytest.mark.parametrize(
    "status,expected", [(case["status"], case["exit_code"]) for case in HTTP_CASES]
)
def test_pending_rejection_and_redirect_are_not_success_or_retried(
    invocation, transport, capsys, status, expected
):
    replies, requests = transport
    payload = {"error": {"code": "synthetic-error"}, "job_id": "kleardata-synthetic"}
    replies.append(
        httpx.Response(
            status,
            json=payload,
            headers={"Location": "https://example.invalid/credential-trap"},
        )
    )

    assert example.main() == expected

    output = capsys.readouterr()
    assert json.loads(output.out) == payload
    assert "synthetic-key" not in output.err
    assert len(requests) == 1


def test_unknown_transport_outcome_keeps_identity_and_does_not_retry(
    invocation, transport, capsys
):
    replies, requests = transport
    replies.append(httpx.ReadTimeout("must not expose synthetic-key"))

    assert example.main() == 2

    output = capsys.readouterr()
    assert "Outcome unknown" in output.err
    assert "original request and idempotency key" in output.err
    assert "synthetic-key" not in output.out + output.err
    assert len(requests) == 1


def test_complete_next_input_is_forwarded_once(invocation, transport, capsys):
    path, body = invocation
    body["input"] = {
        "note_id": "synthetic-note-1",
        "cursor": "synthetic-opaque-cursor",
        "sort": "default",
    }
    path.write_text(json.dumps(body))
    replies, requests = transport
    replies.append(
        httpx.Response(
            200, json=json.loads((ROOT / "response.example.json").read_text())
        )
    )

    assert example.main() == 0

    assert len(requests) == 1
    assert json.loads(requests[0].content)["input"] == body["input"]


def test_business_data_is_preserved_without_an_extra_projection(
    invocation, transport, capsys
):
    replies, requests = transport
    payload = json.loads((ROOT / "response.example.json").read_text())
    payload["data"] = [{"complete_business_field": ["value", None, 3]}]
    replies.append(httpx.Response(200, json=payload))

    assert example.main() == 0

    assert json.loads(capsys.readouterr().out) == payload
    assert len(requests) == 1


@pytest.mark.parametrize(
    "broken",
    ["json", "identity", "budget", "boolean-charge", "missing-id"],
    ids=[
        "invalid-json",
        "wrong-operation",
        "over-budget",
        "boolean-charge",
        "missing-id",
    ],
)
def test_invalid_success_response_is_observable(invocation, transport, capsys, broken):
    replies, requests = transport
    payload = json.loads((ROOT / "response.example.json").read_text())
    if broken == "json":
        response = httpx.Response(200, text="not-json")
    else:
        if broken == "identity":
            payload["meta"]["api_name"] = "another.operation"
        elif broken == "budget":
            payload["meta"]["credits_charged"] = 9
        elif broken == "boolean-charge":
            payload["meta"]["credits_charged"] = True
        else:
            del payload["meta"]["request_id"]
        response = httpx.Response(200, json=payload)
    replies.append(response)

    assert example.main() == 2
    assert capsys.readouterr().err
    assert len(requests) == 1


@pytest.mark.parametrize(
    "invalid",
    ["origin", "key", "budget"],
    ids=["untrusted-origin", "missing-key", "boolean-budget"],
)
def test_local_rejection_sends_no_request(
    invocation, transport, monkeypatch, capsys, invalid
):
    _replies, requests = transport
    if invalid == "origin":
        monkeypatch.setenv("KLEARDATA_BASE_URL", "https://example.invalid")
    elif invalid == "key":
        monkeypatch.delenv("KLEARDATA_API_KEY")
    else:
        path, body = invocation
        body["max_credits"] = True
        path.write_text(json.dumps(body))

    assert example.main() == 1

    output = capsys.readouterr()
    assert "Invalid request or configuration" in output.err
    assert "synthetic-key" not in output.out + output.err
    assert requests == []


@pytest.mark.parametrize(
    "invalid",
    [
        "placeholder",
        "missing-note",
        "empty-note",
        "unicode-key",
        "unicode-idempotency",
        "control-key",
        "control-idempotency",
        "missing-file",
        "json",
    ],
)
def test_invalid_input_is_rejected_before_spending(
    invocation, transport, monkeypatch, capsys, invalid
):
    path, body = invocation
    if invalid == "placeholder":
        body["input"]["note_id"] = "REPLACE_WITH_YOUR_NOTE_ID"
    elif invalid == "missing-note":
        body["input"].pop("note_id")
    elif invalid == "empty-note":
        body["input"]["note_id"] = "  "
    elif invalid == "unicode-key":
        monkeypatch.setenv("KLEARDATA_API_KEY", "synthetic-凭据")
    elif invalid == "control-key":
        monkeypatch.setenv("KLEARDATA_API_KEY", "synthetic-\x01-key")
    elif invalid in {"unicode-idempotency", "control-idempotency"}:
        key = (
            "synthetic-键" if invalid == "unicode-idempotency" else "synthetic-\x00-key"
        )
        monkeypatch.setattr(
            sys,
            "argv",
            ["example", "--input", str(path), "--idempotency-key", key],
        )
    path.write_text("not-json" if invalid == "json" else json.dumps(body))
    if invalid == "missing-file":
        path.unlink()

    assert example.main() == 1

    assert "Invalid request or configuration" in capsys.readouterr().err
    assert transport[1] == []


def test_default_origin_is_kleardata_without_cross_service_fallback(
    invocation, transport, monkeypatch, capsys
):
    monkeypatch.delenv("KLEARDATA_BASE_URL")
    replies, requests = transport
    replies.append(httpx.Response(503, json={"error": {"code": "service_unavailable"}}))

    assert example.main() == 1

    assert len(requests) == 1
    assert requests[0].url.host == "api.kleardata.ai"


def test_explicit_kleardata_origin_uses_only_its_own_service(
    invocation, transport, monkeypatch, capsys
):
    monkeypatch.setenv("KLEARDATA_BASE_URL", "https://api.kleardata.ai")
    replies, requests = transport
    replies.append(
        httpx.Response(
            200, json=json.loads((ROOT / "response.example.json").read_text())
        )
    )

    assert example.main() == 0

    assert len(requests) == 1
    assert requests[0].url.host == "api.kleardata.ai"
