"""Verify four public content contracts through the actual cookbook entrypoints."""

import importlib
import json
import sys
from functools import partial
from pathlib import Path

import httpx
import pytest

from examples._shared import python_request

ROOT = Path(__file__).resolve().parents[1]
SPECS = [
    (
        "kuaishou",
        "video_search",
        "kuaishou_search",
        "/v1/native/social/kuaishou/videos/search",
        "social.kuaishou.video.search",
        "keyword",
        24,
    ),
    (
        "kuaishou",
        "video_detail",
        "kuaishou_detail",
        "/v2/native/social/kuaishou/videos/detail",
        "social.kuaishou.video.detail.v2",
        "photo_id",
        8,
    ),
    (
        "wechat_channels",
        "video_search",
        "channels_search",
        "/v1/native/social/wechat-channels/videos/search",
        "social.wechat_channels.video.search",
        "keyword",
        17,
    ),
    (
        "wechat_channels",
        "video_detail",
        "channels_detail",
        "/v1/native/social/wechat-channels/videos/detail",
        "social.wechat_channels.video.detail",
        "object_id",
        17,
    ),
]
CASES = [
    "success",
    "empty",
    "continuation",
    "missing",
    "placeholder",
    "wrong-operation",
    "over-budget",
    "pending",
    "rejected",
    "redirect",
    "transport",
    "bad-json",
    "unknown-fields",
    "large-id",
]
INPUTS = json.loads((ROOT / "tests/fixtures/social_video_inputs.json").read_text())


def valid_body(operation):
    fields = {
        "kuaishou_search": {"keyword": "合成话题"},
        "kuaishou_detail": {"photo_id": "9000001"},
        "channels_search": {
            "username": "v2_0123456789abcdef@finder",
            "keyword": "合成话题",
            "raw": False,
        },
        "channels_detail": {"object_id": "9000000000000000001", "raw": False},
    }
    return fields[operation]


def invoke(monkeypatch, tmp_path, capsys, spec, inputs, case="success"):
    domain, recipe, _operation, path, api_name, _, cap = spec
    payload = json.loads(
        (ROOT / "examples" / domain / recipe / "response.example.json").read_text()
    )
    if case == "empty":
        payload["data"]["data"]["mixFeeds" if domain == "kuaishou" else "items"] = []
    if case == "wrong-operation":
        payload["meta"]["api_name"] = "social.douyin.video.search"
    if case == "over-budget":
        payload["meta"]["credits_charged"] = cap + 1
    if case == "unknown-fields":
        payload["data"]["synthetic_extra"] = {
            "values": [None, {"text": "保持原样"}],
            "url": "https://example.invalid/?a=1&signature=synthetic%2Bvalue",
        }
    if case == "continuation":
        payload["meta"]["next_input"] = {**inputs, "cursor": "synthetic-next"}
    raw = json.dumps(payload, ensure_ascii=False)
    if case == "large-id":
        raw = raw.replace("9000001", "9007199254740993123")
        payload = json.loads(raw)
    calls = []

    def respond(request):
        calls.append(request)
        if case == "transport":
            raise httpx.ReadTimeout("must not expose synthetic-key")
        if case == "bad-json":
            return httpx.Response(200, text="not-json")
        return httpx.Response(
            {"pending": 202, "rejected": 403, "redirect": 307}.get(case, 200),
            text=raw,
            headers={"content-type": "application/json"},
        )

    monkeypatch.setattr(
        python_request.httpx,
        "AsyncClient",
        partial(httpx.AsyncClient, transport=httpx.MockTransport(respond)),
    )
    monkeypatch.setenv("KLEARDATA_API_KEY", "synthetic-key")
    monkeypatch.setenv("KLEARDATA_BASE_URL", "https://api.kleardata.ai")
    body = {"input": inputs, "max_credits": cap}
    request = tmp_path / "request.json"
    request.write_text(json.dumps(body))
    monkeypatch.setattr(
        sys,
        "argv",
        ["social", "--input", str(request), "--idempotency-key", "original-social-key"],
    )
    result = importlib.import_module(f"examples.{domain}.{recipe}.python.main").main()
    output = capsys.readouterr()
    assert "synthetic-key" not in output.out + output.err
    if calls:
        assert len(calls) == 1
        assert calls[0].url.path == path and calls[0].method == "POST"
        assert calls[0].headers["Idempotency-Key"] == "original-social-key"
        assert json.loads(calls[0].content) == body
    if result == 0:
        assert payload["meta"]["api_name"] == api_name
        assert json.loads(output.out) == payload
        assert output.out == raw + "\n"
    return result, calls


@pytest.mark.parametrize(
    "spec,case",
    [
        (s, c)
        for s in SPECS
        for c in CASES
        if not (s[1] == "video_detail" and c in {"empty", "continuation"})
        and not (s[0] != "kuaishou" and c == "large-id")
    ],
)
def test_public_routes_preserve_fields_and_original_identity(
    monkeypatch, tmp_path, capsys, spec, case
):
    inputs = valid_body(spec[2])
    if case == "missing":
        inputs.pop(spec[5])
    if case == "placeholder":
        inputs[spec[5]] = "REPLACE_WITH_YOUR_INPUT"
    if case == "continuation":
        inputs["cursor"] = "synthetic-opaque"
    result, calls = invoke(monkeypatch, tmp_path, capsys, spec, inputs, case)
    local = case in {"missing", "placeholder"}
    success = case in {"success", "empty", "continuation", "unknown-fields", "large-id"}
    assert result == (
        1 if local or case in {"rejected", "redirect"} else 0 if success else 2
    )
    assert len(calls) == (0 if local else 1)


@pytest.mark.parametrize("case", INPUTS, ids=lambda c: c["operation"] + ":" + c["name"])
def test_reference_shapes_and_search_context_before_sending(
    monkeypatch, tmp_path, capsys, case
):
    spec = next(s for s in SPECS if s[2] == case["operation"])
    result, calls = invoke(monkeypatch, tmp_path, capsys, spec, case["input"])
    assert result == (0 if case["valid"] else 1)
    assert len(calls) == (1 if case["valid"] else 0)


def test_kuaishou_workflow_preserves_selected_id_and_two_request_budgets(
    monkeypatch, tmp_path, capsys
):
    calls = []
    mapping = {s[3]: s for s in SPECS if s[0] == "kuaishou"}

    def respond(request):
        calls.append(request)
        spec = mapping[request.url.path]
        return httpx.Response(
            200,
            json=json.loads(
                (
                    ROOT / "examples/kuaishou" / spec[1] / "response.example.json"
                ).read_text()
            ),
        )

    monkeypatch.setattr(
        python_request.httpx,
        "AsyncClient",
        partial(httpx.AsyncClient, transport=httpx.MockTransport(respond)),
    )
    monkeypatch.setenv("KLEARDATA_API_KEY", "synthetic-key")
    monkeypatch.setenv("KLEARDATA_BASE_URL", "https://api.kleardata.ai")
    selected = None
    for spec in mapping.values():
        request = tmp_path / (spec[1] + ".json")
        request.write_text(
            json.dumps(
                {
                    "input": {spec[5]: "合成话题" if selected is None else selected},
                    "max_credits": spec[6],
                }
            )
        )
        monkeypatch.setattr(
            sys,
            "argv",
            ["social", "--input", str(request), "--idempotency-key", "new-" + spec[1]],
        )
        assert (
            importlib.import_module(f"examples.kuaishou.{spec[1]}.python.main").main()
            == 0
        )
        page = json.loads(capsys.readouterr().out)
        if spec[1] == "video_search":
            selected = str(page["data"]["data"]["mixFeeds"][0]["feed"]["photo_id"])
        else:
            assert str(page["data"]["data"]["photos"][0]["photo_id"]) == selected
    assert len(calls) == 2 and len({r.headers["Idempotency-Key"] for r in calls}) == 2
    assert sum(json.loads(r.content)["max_credits"] for r in calls) == 32
