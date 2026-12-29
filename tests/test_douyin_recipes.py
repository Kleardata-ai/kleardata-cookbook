"""Check Douyin routing, bounded requests and a keyword-to-video example."""

import importlib
import json
import sys
from functools import partial
from pathlib import Path

import httpx
import pytest

from examples._shared import python_request

ROOT = Path(__file__).resolve().parents[1] / "examples/douyin"
SPECS = [
    ("video_search", "/v1/native/social/douyin/videos/search", "keyword", 16),
    ("video_detail", "/v1/native/social/douyin/videos/detail", "video_id", 8),
]


CASES = [
    "success",
    "empty",
    "continuation",
    "missing",
    "placeholder",
    "invalid",
    "wrong-operation",
    "over-budget",
    "pending",
    "rejected",
    "redirect",
    "transport",
    "bad-json",
    "unknown-fields",
]


@pytest.mark.parametrize(
    "recipe,path,field,cap,case",
    [
        (*spec, case)
        for spec in SPECS
        for case in CASES
        if spec[0] != "video_detail" or case not in {"empty", "continuation"}
    ],
)
def test_douyin_entrypoint_keeps_its_contract_without_retry(
    monkeypatch, tmp_path, capsys, recipe, path, field, cap, case
):
    entry = importlib.import_module(f"examples.douyin.{recipe}.python.main")
    body = json.loads((ROOT / recipe / "request.example.json").read_text())
    body["input"][field] = "扫地机器人" if field == "keyword" else "synthetic-video-1"
    if case == "missing":
        del body["input"][field]
    elif case == "placeholder":
        body["input"][field] = "REPLACE_WITH_YOUR_INPUT"
    elif case == "invalid":
        body["input"][field] = (
            "📝" * 101 if field == "keyword" else "https://example.invalid/video/1"
        )
    elif case == "continuation":
        body["input"].update(
            cursor="synthetic-opaque",
            search_id="synthetic-search",
            backtrace="synthetic-backtrace",
            sort_type="0",
        )
    payload = json.loads((ROOT / recipe / "response.example.json").read_text())
    if case == "empty":
        payload["data"]["data"]["aweme_list"] = []
    elif case == "wrong-operation":
        payload["meta"]["api_name"] = "social.xhs.note.search.v2"
    elif case == "over-budget":
        payload["meta"]["credits_charged"] = cap + 1
    elif case == "unknown-fields":
        payload["data"]["synthetic_extra"] = {
            "nested": [None, {"value": "保留原文"}],
            "url": "https://example.invalid/?a=1&signature=synthetic%2Bvalue",
        }
    elif case == "continuation":
        payload["meta"]["next_input"] = {**body["input"], "cursor": "synthetic-next"}
    calls = []

    def respond(request):
        calls.append(request)
        if case == "transport":
            raise httpx.ReadTimeout("must not disclose synthetic-key")
        if case == "bad-json":
            return httpx.Response(200, text="not-json")
        return httpx.Response(
            {"pending": 202, "rejected": 403, "redirect": 307}.get(case, 200),
            json=payload,
        )

    monkeypatch.setattr(
        python_request.httpx,
        "AsyncClient",
        partial(httpx.AsyncClient, transport=httpx.MockTransport(respond)),
    )
    monkeypatch.setenv("KLEARDATA_API_KEY", "synthetic-key")
    monkeypatch.setenv("KLEARDATA_BASE_URL", "https://api.kleardata.ai")
    request_path = tmp_path / "request.json"
    request_path.write_text(json.dumps(body))
    monkeypatch.setattr(
        sys,
        "argv",
        [
            "douyin",
            "--input",
            str(request_path),
            "--idempotency-key",
            "original-video-key",
        ],
    )
    local = case in {"missing", "placeholder", "invalid"}
    success = case in {"success", "empty", "continuation", "unknown-fields"}
    assert entry.main() == (
        1 if local or case in {"rejected", "redirect"} else 0 if success else 2
    )
    assert len(calls) == (0 if local else 1)
    output = capsys.readouterr()
    assert "synthetic-key" not in output.out + output.err
    if calls:
        assert calls[0].method == "POST"
        assert calls[0].url.path == path
        assert calls[0].headers["Idempotency-Key"] == "original-video-key"
        assert json.loads(calls[0].content) == body
    if success:
        assert payload["meta"][
            "api_name"
        ] == "social.douyin.video." + recipe.removeprefix("video_")
        assert json.loads(output.out) == payload


@pytest.mark.parametrize(
    "recipe,value,expected",
    [
        ("video_search", "📝" * 100, 0),
        ("video_search", "📝" * 101, 1),
        ("video_detail", "a" * 64, 0),
        ("video_detail", "a" * 65, 1),
        ("video_detail", " ", 1),
        ("video_detail", "1/2", 1),
    ],
)
def test_douyin_input_limits_are_checked_before_sending(
    monkeypatch, tmp_path, capsys, recipe, value, expected
):
    field = "keyword" if recipe == "video_search" else "video_id"
    body = {"input": {field: value}, "max_credits": 16}
    calls = []
    response = json.loads((ROOT / recipe / "response.example.json").read_text())

    def respond(request):
        calls.append(request)
        return httpx.Response(200, json=response)

    monkeypatch.setattr(
        python_request.httpx,
        "AsyncClient",
        partial(httpx.AsyncClient, transport=httpx.MockTransport(respond)),
    )
    monkeypatch.setenv("KLEARDATA_API_KEY", "synthetic-key")
    monkeypatch.setenv("KLEARDATA_BASE_URL", "https://api.kleardata.ai")
    path = tmp_path / "request.json"
    path.write_text(json.dumps(body))
    monkeypatch.setattr(
        sys, "argv", ["douyin", "--input", str(path), "--idempotency-key", "bounded-id"]
    )
    assert (
        importlib.import_module(f"examples.douyin.{recipe}.python.main").main()
        == expected
    )
    assert len(calls) == (1 if expected == 0 else 0)
    capsys.readouterr()


def test_keyword_to_video_uses_same_id_two_keys_and_combined_cap(
    monkeypatch, tmp_path, capsys
):
    calls = []
    by_path = {path: recipe for recipe, path, _, _ in SPECS}

    def respond(request):
        calls.append(request)
        fixture = ROOT / by_path[request.url.path] / "response.example.json"
        return httpx.Response(200, json=json.loads(fixture.read_text()))

    monkeypatch.setattr(
        python_request.httpx,
        "AsyncClient",
        partial(httpx.AsyncClient, transport=httpx.MockTransport(respond)),
    )
    monkeypatch.setenv("KLEARDATA_API_KEY", "synthetic-key")
    monkeypatch.setenv("KLEARDATA_BASE_URL", "https://api.kleardata.ai")
    selected = None
    for recipe, _, field, cap in SPECS:
        value = "扫地机器人" if field == "keyword" else selected
        path = tmp_path / (recipe + ".json")
        path.write_text(json.dumps({"input": {field: value}, "max_credits": cap}))
        monkeypatch.setattr(
            sys,
            "argv",
            ["douyin", "--input", str(path), "--idempotency-key", "unique-" + recipe],
        )
        assert (
            importlib.import_module(f"examples.douyin.{recipe}.python.main").main() == 0
        )
        page = json.loads(capsys.readouterr().out)
        if recipe == "video_search":
            selected = page["data"]["data"]["aweme_list"][0]["aweme_id"]
        else:
            assert page["data"]["data"]["aweme_detail"]["aweme_id"] == selected
    assert len(calls) == 2
    assert len({request.headers["Idempotency-Key"] for request in calls}) == 2
    assert sum(json.loads(request.content)["max_credits"] for request in calls) == 24
