"""Protect local exports from malformed results, overwrites and spreadsheet formulas."""

import csv
import json
import sys
from pathlib import Path

import pytest

from examples.xiaohongshu.comments_to_csv.python.main import export_comments, main

FIXTURE = (
    Path(__file__).resolve().parents[1]
    / "examples/xiaohongshu/note_comments/response.example.json"
)


@pytest.mark.parametrize("empty", [False, True])
def test_valid_page_exports_rows_or_header_only_without_changing_source(
    tmp_path, empty
):
    payload = json.loads(FIXTURE.read_text())
    if empty:
        payload["data"]["data"]["comments"] = []
    else:
        payload["data"]["data"]["comments"][0]["content"] = '合成,评论\n"保留换行"'
    source, output = tmp_path / "page.json", tmp_path / "comments.csv"
    original = json.dumps(payload, ensure_ascii=False)
    source.write_text(original, encoding="utf-8")

    assert export_comments(source, output) == (0 if empty else 1)

    assert source.read_text(encoding="utf-8") == original
    assert output.read_bytes().startswith(b"\xef\xbb\xbf")
    with output.open(encoding="utf-8-sig", newline="") as file:
        rows = list(csv.DictReader(file))
    assert len(rows) == (0 if empty else 1)
    if rows:
        assert rows[0]["content"] == payload["data"]["data"]["comments"][0]["content"]
        assert rows[0]["request_id"] == payload["meta"]["request_id"]


@pytest.mark.parametrize("field", ["content", "nickname", "id", "request_id"])
@pytest.mark.parametrize(
    "value",
    [
        "=1+1",
        "+SUM(1,2)",
        "-1+2",
        "@SUM(1)",
        "  =1+1",
        "\tplain",
        "\rplain",
        "\ufeff=1+1",
    ],
)
def test_untrusted_csv_cells_cannot_start_a_spreadsheet_formula(tmp_path, field, value):
    payload = json.loads(FIXTURE.read_text())
    comment = payload["data"]["data"]["comments"][0]
    target = (
        payload["meta"]
        if field == "request_id"
        else comment["user"]
        if field == "nickname"
        else comment
    )
    target[field] = value
    source, output = tmp_path / "page.json", tmp_path / "comments.csv"
    source.write_text(json.dumps(payload))

    assert export_comments(source, output) == 1

    with output.open(encoding="utf-8-sig", newline="") as file:
        row = next(csv.DictReader(file))
    column = {"nickname": "author_name", "id": "comment_id"}.get(field, field)
    assert row[column] == "'" + value
    assert json.loads(source.read_text()) == payload


@pytest.mark.parametrize(
    "corrupt",
    [
        "error",
        "operation",
        "reply-operation",
        "identity",
        "settlement",
        "missing-data",
        "null-data",
        "missing-comments",
        "null-comments",
        "record",
        "author",
        "field",
    ],
)
def test_invalid_result_is_rejected_without_creating_an_empty_export(tmp_path, corrupt):
    payload = json.loads(FIXTURE.read_text())
    if corrupt == "error":
        payload["error"] = {"code": "service_unavailable"}
    elif corrupt == "operation":
        payload["meta"]["api_name"] = "social.xhs.note.search"
    elif corrupt == "reply-operation":
        payload["meta"]["api_name"] = "social.xhs.comment.replies"
    elif corrupt == "identity":
        del payload["meta"]["request_id"]
    elif corrupt == "settlement":
        payload["meta"]["credits_charged"] = True
    elif corrupt == "missing-data":
        del payload["data"]
    elif corrupt == "null-data":
        payload["data"] = None
    elif corrupt == "missing-comments":
        del payload["data"]["data"]["comments"]
    elif corrupt == "null-comments":
        payload["data"]["data"]["comments"] = None
    elif corrupt == "record":
        payload["data"]["data"]["comments"].append("invalid")
    elif corrupt == "author":
        payload["data"]["data"]["comments"][0]["user"] = []
    else:
        payload["data"]["data"]["comments"][0]["content"] = {"unexpected": "object"}
    source, output = tmp_path / "page.json", tmp_path / "comments.csv"
    source.write_text(json.dumps(payload))

    with pytest.raises((TypeError, ValueError)):
        export_comments(source, output)

    assert not output.exists()


def test_existing_export_is_not_overwritten(tmp_path, monkeypatch, capsys):
    output = tmp_path / "comments.csv"
    output.write_text("original export")
    monkeypatch.setattr(
        sys, "argv", ["export", "--input", str(FIXTURE), "--output", str(output)]
    )

    assert main() == 1

    assert output.read_text() == "original export"
    assert "Export failed" in capsys.readouterr().err


def test_optional_missing_or_null_values_remain_empty_cells(tmp_path):
    payload = json.loads(FIXTURE.read_text())
    payload["data"]["data"]["comments"] = [{"content": "synthetic", "user": None}]
    source, output = tmp_path / "page.json", tmp_path / "comments.csv"
    source.write_text(json.dumps(payload))
    assert export_comments(source, output) == 1
    with output.open(encoding="utf-8-sig", newline="") as file:
        row = next(csv.DictReader(file))
    assert (
        row["content"] == "synthetic"
        and row["author_name"] == ""
        and row["comment_id"] == ""
    )
