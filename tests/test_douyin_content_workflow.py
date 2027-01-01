"""Verify local evidence preparation, identity binding and publication boundaries."""

import copy
import csv
import json
import re
import sys
from pathlib import Path

import pytest

from examples.douyin.keyword_to_video.python import main as workflow

ROOT = Path(__file__).resolve().parents[1] / "examples/douyin/keyword_to_video"


@pytest.mark.parametrize(
    "suffix,keyword,english",
    [("", "扫地机器人", False), (".en", "robot vacuum", True)],
)
def test_localized_fixture_bundles_keep_the_same_coverage(
    tmp_path, suffix, keyword, english
):
    evidence = workflow.prepare(
        ROOT / f"search.example{suffix}.json",
        ROOT / f"detail.example{suffix}.json",
        keyword,
        tmp_path / "results",
    )
    assert evidence["keyword"] == keyword
    assert evidence["coverage"]["unique_videos"] == 3
    assert evidence["coverage"]["snapshot_rows"] == 4
    assert evidence["coverage"]["selected_details"] == 1
    assert evidence["search_videos"][2]["description"] is None
    assert evidence["search_videos"][1]["play_count"] == 0
    if english:
        assert not re.search(
            r"[\u3400-\u9fff]", json.dumps(evidence, ensure_ascii=False)
        )


def result(operation, data):
    return {
        "data": {"data": data, "params": {"keyword": "扫地机器人"}},
        "meta": {
            "api_name": "social.douyin.video." + operation,
            "request_id": "synthetic-" + operation,
            "credits_charged": 17 if operation == "search" else 2,
        },
    }


@pytest.fixture
def inputs(tmp_path):
    videos = [
        {
            "aweme_id": "synthetic-one",
            "desc": '墙角,桌腿\n"原文"',
            "create_time": 1700000000,
            "statistics": {"digg_count": 0, "comment_count": 3},
        },
        {"aweme_id": "synthetic-two", "desc": None, "statistics": None},
    ]
    detail = copy.deepcopy(videos[0])
    detail["desc"] = "selected detail text"
    detail["statistics"]["digg_count"] = 5
    search, selected = tmp_path / "search.json", tmp_path / "detail.json"
    search.write_text(
        json.dumps(result("search", {"aweme_list": videos}), ensure_ascii=False)
    )
    selected.write_text(
        json.dumps(result("detail", {"aweme_detail": detail}), ensure_ascii=False)
    )
    return search, selected, tmp_path / "output"


@pytest.mark.parametrize("wrapped", [False, True])
def test_export_keeps_distinct_snapshots_nulls_exact_text_and_source_identity(
    inputs, wrapped
):
    search, detail, output = inputs
    page = json.loads(search.read_text())
    if wrapped:
        videos = page["data"]["data"]["aweme_list"]
        page["data"]["data"] = {
            "aweme_list": None,
            "data": [{"aweme_info": row} for row in videos],
        }
        search.write_text(json.dumps(page))
    before = search.read_bytes(), detail.read_bytes()

    evidence = workflow.prepare(search, detail, "扫地机器人", output)

    assert (search.read_bytes(), detail.read_bytes()) == before
    assert json.loads((output / "analysis-input.json").read_text()) == evidence
    assert evidence["coverage"] == {
        "search_records": 2,
        "excluded_related_search_cards": 0,
        "unique_videos": 2,
        "selected_details": 1,
        "snapshot_rows": 3,
        "search_with_description": 1,
        "search_without_description": 1,
    }
    assert evidence["selected_detail"]["video_id"] == "synthetic-one"
    assert evidence["search_videos"][0]["like_count"] == 0
    assert evidence["selected_detail"]["like_count"] == 5
    assert evidence["search_videos"][0]["play_count"] is None
    assert evidence["search_videos"][1]["description"] is None
    assert (output / "videos.csv").read_bytes().startswith(b"\xef\xbb\xbf")
    with (output / "videos.csv").open(encoding="utf-8-sig", newline="") as stream:
        rows = list(csv.DictReader(stream))
    assert len(rows) == 3
    assert [row["snapshot"] for row in rows] == ["search", "search", "detail"]
    assert rows[0]["description"] == '墙角,桌腿\n"原文"'
    assert rows[0]["like_count"] == "0" and rows[0]["play_count"] == ""
    assert rows[-1]["request_id"] == "synthetic-detail"
    assert evidence["requests"]["search"]["credits_charged"] == 17
    assert evidence["requests"]["detail"]["credits_charged"] == 2


@pytest.mark.parametrize("wrapped", [False, True])
def test_explicit_empty_search_needs_no_detail_and_exports_header_only(inputs, wrapped):
    search, _, output = inputs
    data = {"aweme_list": None, "data": []} if wrapped else {"aweme_list": []}
    search.write_text(json.dumps(result("search", data)))
    evidence = workflow.prepare(search, None, "扫地机器人", output)
    assert evidence["coverage"]["unique_videos"] == 0
    assert evidence["coverage"]["snapshot_rows"] == 0
    assert evidence["selected_detail"] is None
    assert evidence["requests"]["detail"] is None
    with (output / "videos.csv").open(encoding="utf-8-sig", newline="") as stream:
        assert list(csv.DictReader(stream)) == []


@pytest.mark.parametrize(
    "case",
    [
        "missing-list",
        "null-list",
        "ambiguous-lists",
        "wrong-list-type",
        "bad-record",
        "missing-wrapper",
        "missing-id",
        "numeric-id",
        "duplicate-id",
        "invalid-statistics",
        "negative-count",
        "boolean-count",
        "string-count",
        "wrong-stats-id",
        "wrong-text",
        "boolean-timestamp",
        "wrong-detail-id",
        "missing-detail",
        "empty-with-detail",
        "wrong-keyword",
    ],
)
def test_bad_business_input_never_creates_a_bundle(inputs, case):
    search, detail, output = inputs
    page = json.loads(search.read_text())
    data = page["data"]["data"]
    video = data["aweme_list"][0]
    if case == "missing-list":
        data.clear()
    elif case == "null-list":
        data["aweme_list"] = None
    elif case == "ambiguous-lists":
        data["data"] = []
    elif case == "wrong-list-type":
        data["aweme_list"] = {}
    elif case == "bad-record":
        data["aweme_list"].append("bad")
    elif case == "missing-wrapper":
        data.clear()
        data["data"] = [{}]
    elif case == "missing-id":
        video.pop("aweme_id")
    elif case == "numeric-id":
        video["aweme_id"] = 123
    elif case == "duplicate-id":
        data["aweme_list"].append(copy.deepcopy(video))
    elif case == "invalid-statistics":
        video["statistics"] = []
    elif case in {"negative-count", "boolean-count", "string-count"}:
        video["statistics"]["digg_count"] = {
            "negative-count": -1,
            "boolean-count": True,
            "string-count": "3",
        }[case]
    elif case == "wrong-stats-id":
        video["statistics"]["aweme_id"] = "other"
    elif case == "wrong-text":
        video["desc"] = {}
    elif case == "boolean-timestamp":
        video["create_time"] = True
    elif case == "wrong-detail-id":
        other = json.loads(detail.read_text())
        other["data"]["data"]["aweme_detail"]["aweme_id"] = "other"
        detail.write_text(json.dumps(other))
    elif case == "missing-detail":
        detail = None
    elif case == "empty-with-detail":
        data["aweme_list"] = []
    elif case == "wrong-keyword":
        page["data"]["params"]["keyword"] = "different"
    search.write_text(json.dumps(page))
    with pytest.raises((TypeError, ValueError)):
        workflow.prepare(search, detail, "扫地机器人", output)
    assert not output.exists()


@pytest.mark.parametrize("which", ["search", "detail"])
@pytest.mark.parametrize(
    "case",
    [
        "error",
        "pending",
        "wrong-api",
        "missing-request",
        "boolean-charge",
        "null-data",
        "business-code",
        "business-status",
    ],
)
def test_unconfirmed_responses_are_rejected(inputs, which, case):
    search, detail, output = inputs
    path = search if which == "search" else detail
    page = json.loads(path.read_text())
    if case == "error":
        page["error"] = {"code": "service_unavailable"}
    elif case == "pending":
        page = {"job_id": "synthetic", "status": "running"}
    elif case == "wrong-api":
        page["meta"]["api_name"] = "another.operation"
    elif case == "missing-request":
        page["meta"]["request_id"] = ""
    elif case == "boolean-charge":
        page["meta"]["credits_charged"] = True
    elif case == "business-code":
        page["data"]["code"] = 500
    elif case == "business-status":
        page["data"]["data"]["status_code"] = 1
    else:
        page["data"] = None
    path.write_text(json.dumps(page))
    with pytest.raises((TypeError, ValueError)):
        workflow.prepare(search, detail, "扫地机器人", output)
    assert not output.exists()


@pytest.mark.parametrize("description", ["=SUM(1,2)", "\ttext", "\ufeff=1+1"])
def test_csv_is_safe_and_analysis_text_stays_exact(inputs, description):
    search, detail, output = inputs
    page = json.loads(search.read_text())
    video = page["data"]["data"]["aweme_list"][0]
    video["desc"] = description
    video["author"] = {
        "nickname": "private-name-sentinel",
        "uid": "private-id-sentinel",
    }
    video["authentication_token"] = "private-token-sentinel"
    search.write_text(json.dumps(page))
    evidence = workflow.prepare(search, detail, "扫地机器人", output)
    assert evidence["search_videos"][0]["description"] == description
    with (output / "videos.csv").open(encoding="utf-8-sig", newline="") as stream:
        assert next(csv.DictReader(stream))["description"] == "'" + description
    for path in output.iterdir():
        assert "private-" not in path.read_text(encoding="utf-8-sig")


def test_existing_output_is_preserved_and_cli_is_observable(
    inputs, monkeypatch, capsys
):
    search, detail, output = inputs
    output.mkdir()
    sentinel = output / "keep.txt"
    sentinel.write_text("keep")
    monkeypatch.setattr(
        sys,
        "argv",
        [
            "prepare",
            "--search",
            str(search),
            "--detail",
            str(detail),
            "--keyword",
            "扫地机器人",
            "--output",
            str(output),
        ],
    )
    assert workflow.main() == 1
    assert sentinel.read_text() == "keep" and len(list(output.iterdir())) == 1
    assert "failed" in capsys.readouterr().err.lower()


def test_output_write_failure_cleans_only_the_new_bundle(inputs, monkeypatch):
    search, detail, output = inputs
    original = Path.write_text

    def fail_second(path, *args, **kwargs):
        if path.name == "analysis-input.json":
            raise OSError("synthetic disk error")
        return original(path, *args, **kwargs)

    monkeypatch.setattr(Path, "write_text", fail_second)
    with pytest.raises(OSError):
        workflow.prepare(search, detail, "扫地机器人", output)
    assert not output.exists()
    assert search.is_file() and detail.is_file()


@pytest.mark.parametrize("language", ["", ".zh-CN"])
def test_report_quotes_reference_the_correct_snapshot(language):
    suffix = ".en" if not language else ""
    search = json.loads((ROOT / f"search.example{suffix}.json").read_text())
    detail = json.loads((ROOT / f"detail.example{suffix}.json").read_text())
    source = {
        f"search-{row['aweme_info']['aweme_id']}": row["aweme_info"]["desc"]
        for row in search["data"]["data"]["data"]
        if isinstance(row.get("aweme_info"), dict)
    }
    selected = detail["data"]["data"]["aweme_detail"]
    source[f"detail-{selected['aweme_id']}"] = selected["desc"]
    report = (ROOT / f"report.example{language}.md").read_text()
    definitions = dict(re.findall(r"^\[\^([^\]]+)\]: (.+)$", report, re.MULTILINE))
    references = set(re.findall(r"\[\^([^\]]+)\](?!:)", report))
    assert len(definitions) == 3 and references == set(definitions)
    assert all(quote == source[key] for key, quote in definitions.items())


def test_related_search_card_is_counted_but_not_exported_as_a_video(inputs):
    search, detail, output = inputs
    page = json.loads(search.read_text())
    videos = page["data"]["data"]["aweme_list"]
    page["data"]["data"] = {
        "aweme_list": None,
        "data": [
            {"aweme_info": videos[0]},
            {
                "type": 6,
                "doc_type": 108,
                "related_word_list": [{"word": "synthetic-related-term"}],
            },
            {"aweme_info": videos[1]},
        ],
    }
    search.write_text(json.dumps(page))
    evidence = workflow.prepare(search, detail, "扫地机器人", output)
    assert evidence["coverage"]["search_records"] == 3
    assert evidence["coverage"]["unique_videos"] == 2
    assert evidence["coverage"]["excluded_related_search_cards"] == 1
    assert evidence["coverage"]["snapshot_rows"] == 3
    assert "synthetic-related-term" not in (output / "analysis-input.json").read_text()


@pytest.mark.parametrize("keyword", ["", "  ", "📝" * 101])
def test_invalid_keyword_stops_before_creating_output(inputs, keyword):
    search, detail, output = inputs
    with pytest.raises(ValueError):
        workflow.prepare(search, detail, keyword, output)
    assert not output.exists()


@pytest.mark.parametrize(
    "card",
    [
        {"type": 6, "doc_type": 108, "related_word_list": None},
        {"type": 1, "doc_type": 153, "related_word_list": []},
    ],
)
def test_incomplete_or_video_cards_cannot_be_silently_excluded(inputs, card):
    search, detail, output = inputs
    page = json.loads(search.read_text())
    page["data"]["data"] = {"data": [card]}
    search.write_text(json.dumps(page))
    with pytest.raises((TypeError, ValueError)):
        workflow.prepare(search, detail, "扫地机器人", output)
    assert not output.exists()


def test_reference_report_counts_and_metrics_match_the_synthetic_inputs(tmp_path):
    evidence = workflow.prepare(
        ROOT / "search.example.json",
        ROOT / "detail.example.json",
        "扫地机器人",
        tmp_path / "bundle",
    )
    assert evidence["coverage"] == {
        "search_records": 4,
        "excluded_related_search_cards": 1,
        "unique_videos": 3,
        "search_with_description": 2,
        "search_without_description": 1,
        "selected_details": 1,
        "snapshot_rows": 4,
    }
    assert evidence["search_videos"][0]["like_count"] == 12
    assert evidence["selected_detail"]["like_count"] == 15
    assert evidence["search_videos"][0]["play_count"] is None
    assert evidence["search_videos"][1]["play_count"] == 0
