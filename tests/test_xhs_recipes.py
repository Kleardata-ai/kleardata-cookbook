"""Exercise actual search, detail and comments entrypoints over their shared boundary."""

from __future__ import annotations

import importlib
import json
import sys
from functools import partial
from pathlib import Path

import httpx
import pytest

from examples.xiaohongshu._shared import python_request
from examples.xiaohongshu.comments_to_csv.python.main import export_comments

ROOT = Path(__file__).resolve().parents[1] / "examples/xiaohongshu"


@pytest.mark.parametrize("operation", ["search", "detail", "comments"])
@pytest.mark.parametrize(
    "case",
    [
        "success",
        "wrong-operation",
        "missing-input",
        "placeholder",
        "over-budget",
        "budget-limit",
        "stale-version",
    ],
)
def test_task_entrypoints_keep_their_own_route_input_and_response_identity(
    monkeypatch,
    tmp_path,
    capsys,
    operation,
    case,
):
    recipe = "note_" + operation
    entrypoint = importlib.import_module(f"examples.xiaohongshu.{recipe}.python.main")
    body = json.loads((ROOT / recipe / "request.example.json").read_text())
    field = "query" if operation == "search" else "note_id"
    body["input"][field] = "coffee" if operation == "search" else "synthetic-note-1"
    if case == "missing-input":
        del body["input"][field]
    if case == "placeholder":
        body["input"][field] = (
            "REPLACE_WITH_YOUR_QUERY"
            if operation == "search"
            else "REPLACE_WITH_YOUR_NOTE_ID"
        )
    if case == "budget-limit":
        body["max_credits"] = 1_000_000_001
    payload = json.loads((ROOT / recipe / "response.example.json").read_text())
    if case == "stale-version":
        payload["meta"]["api_name"] = (
            "social.xhs.note." + operation + (".v2" if operation == "comments" else "")
        )
    if case == "wrong-operation":
        payload["meta"]["api_name"] = "another.operation"
    if case == "over-budget":
        payload["meta"]["credits_charged"] = body["max_credits"] + 1
    calls = []

    def handle(request):
        calls.append(request)
        return httpx.Response(200, json=payload)

    monkeypatch.setattr(
        python_request.httpx,
        "AsyncClient",
        partial(httpx.AsyncClient, transport=httpx.MockTransport(handle)),
    )
    monkeypatch.setenv("KLEARDATA_API_KEY", "synthetic-key")
    monkeypatch.setenv("KLEARDATA_BASE_URL", "https://api.kleardata.ai")
    path = tmp_path / "request.json"
    path.write_text(json.dumps(body))
    monkeypatch.setattr(
        sys,
        "argv",
        ["recipe", "--input", str(path), "--idempotency-key", "original-" + operation],
    )

    result = entrypoint.main()

    local_rejection = case in {"missing-input", "placeholder", "budget-limit"}
    assert result == (1 if local_rejection else 0 if case == "success" else 2)
    assert len(calls) == (0 if local_rejection else 1)
    if calls:
        assert calls[0].url.path == (
            "/v1/native/social/xhs/notes/comments"
            if operation == "comments"
            else "/v2/native/social/xhs/notes/" + operation
        )
        assert calls[0].headers["Idempotency-Key"] == "original-" + operation
        assert json.loads(calls[0].content) == body
        assert json.loads(capsys.readouterr().out) == payload


def test_search_query_limit_is_checked_before_sending(monkeypatch, tmp_path, capsys):
    from examples.xiaohongshu.note_search.python.main import main

    path = tmp_path / "request.json"
    path.write_text(json.dumps({"input": {"query": "x" * 201}, "max_credits": 8}))
    monkeypatch.setenv("KLEARDATA_API_KEY", "synthetic-key")
    monkeypatch.setattr(
        sys,
        "argv",
        ["recipe", "--input", str(path), "--idempotency-key", "original-search"],
    )

    def must_not_send(*args, **kwargs):
        pytest.fail("Invalid input must not create an HTTP client")

    monkeypatch.setattr(python_request.httpx, "AsyncClient", must_not_send)
    assert main() == 1
    assert "Invalid request" in capsys.readouterr().err


def test_keyword_to_one_note_and_csv_uses_three_distinct_bounded_requests(
    monkeypatch, tmp_path, capsys
):
    """Exercise selection, all real entrypoints and local export with synthetic HTTP."""
    calls = []

    def handle(request):
        calls.append(request)
        operation = request.url.path.rsplit("/", 1)[-1]
        return httpx.Response(
            200,
            json=json.loads(
                (ROOT / ("note_" + operation) / "response.example.json").read_text()
            ),
        )

    monkeypatch.setattr(
        python_request.httpx,
        "AsyncClient",
        partial(httpx.AsyncClient, transport=httpx.MockTransport(handle)),
    )
    monkeypatch.setenv("KLEARDATA_API_KEY", "synthetic-key")
    monkeypatch.setenv("KLEARDATA_BASE_URL", "https://api.kleardata.ai")
    selected = None
    for operation in ("search", "detail", "comments"):
        entrypoint = importlib.import_module(
            f"examples.xiaohongshu.note_{operation}.python.main"
        )
        body = {
            "input": {"query": "coffee"}
            if operation == "search"
            else {"note_id": selected},
            "max_credits": 8,
        }
        request_path = tmp_path / (operation + "-request.json")
        request_path.write_text(json.dumps(body))
        monkeypatch.setattr(
            sys,
            "argv",
            [
                "recipe",
                "--input",
                str(request_path),
                "--idempotency-key",
                "unique-" + operation,
            ],
        )
        assert entrypoint.main() == 0
        saved = tmp_path / (operation + "-result.json")
        saved.write_text(capsys.readouterr().out)
        payload = json.loads(saved.read_text())
        if operation == "search":
            selected = payload["data"]["data"]["items"][0]["note"]["id"]
        elif operation == "detail":
            assert payload["data"]["data"][0]["note_list"][0]["id"] == selected
        else:
            assert payload["data"]["data"]["comments"][0]["note_id"] == selected
            assert export_comments(saved, tmp_path / "comments.csv") == 1

    assert len(calls) == 3
    assert len({request.headers["Idempotency-Key"] for request in calls}) == 3
    assert sum(json.loads(request.content)["max_credits"] for request in calls) == 24
