"""Verify reply routing, parent identities and complete continuation forwarding."""

import json
import sys
from functools import partial
from pathlib import Path

import httpx
import pytest

from examples.xiaohongshu._shared import python_request
from examples.xiaohongshu.comment_replies.python.main import main

ROOT = Path(__file__).resolve().parents[1] / "examples/xiaohongshu/comment_replies"


@pytest.mark.parametrize(
    "case",
    [
        "success",
        "continuation",
        "missing-note",
        "missing-parent",
        "placeholder-parent",
        "wrong-version",
        "wrong-operation",
        "pending",
        "rejected",
        "transport",
    ],
)
def test_reply_cli_preserves_both_parent_fields_and_never_retries(
    monkeypatch, tmp_path, capsys, case
):
    body = {
        "input": {"note_id": "synthetic-note-1", "comment_id": "synthetic-parent-1"},
        "max_credits": 8,
    }
    if case == "continuation":
        body["input"]["start"] = "synthetic-opaque-next-start"
    elif case == "missing-note":
        del body["input"]["note_id"]
    elif case == "missing-parent":
        del body["input"]["comment_id"]
    elif case == "placeholder-parent":
        body["input"]["comment_id"] = "REPLACE_WITH_YOUR_COMMENT_ID"
    path = tmp_path / "request.json"
    path.write_text(json.dumps(body))
    payload = json.loads((ROOT / "response.example.json").read_text())
    if case == "wrong-version":
        payload["meta"]["api_name"] += ".v2"
    elif case == "wrong-operation":
        payload["meta"]["api_name"] = "social.xhs.note.comments"
    calls = []

    def respond(request):
        calls.append(request)
        if case == "transport":
            raise httpx.ReadTimeout("must not expose synthetic-key")
        return httpx.Response(
            202 if case == "pending" else 400 if case == "rejected" else 200,
            json=payload,
        )

    monkeypatch.setattr(
        python_request.httpx,
        "AsyncClient",
        partial(httpx.AsyncClient, transport=httpx.MockTransport(respond)),
    )
    monkeypatch.setenv("KLEARDATA_API_KEY", "synthetic-key")
    monkeypatch.setenv("KLEARDATA_BASE_URL", "https://api.kleardata.ai")
    monkeypatch.setattr(
        sys,
        "argv",
        ["replies", "--input", str(path), "--idempotency-key", "original-reply-page"],
    )

    result = main()

    local = case in {"missing-note", "missing-parent", "placeholder-parent"}
    assert result == (
        1
        if local or case == "rejected"
        else 0
        if case in {"success", "continuation"}
        else 2
    )
    assert len(calls) == (0 if local else 1)
    output = capsys.readouterr()
    assert "synthetic-key" not in output.out + output.err
    if calls:
        assert calls[0].url.path == "/v1/native/social/xhs/comments/replies"
        assert calls[0].headers["Idempotency-Key"] == "original-reply-page"
        assert json.loads(calls[0].content) == body
    if case in {"success", "continuation"}:
        assert json.loads(output.out) == payload
