"""Check evidence preparation, coverage, privacy fields and worked-example quotes."""

import csv
import json
import re
import struct
import sys
from pathlib import Path

import pytest

from examples.xiaohongshu.comments_to_csv.python.main import export_comments
from examples.xiaohongshu.comments_to_insights.python.main import main, prepare_comments

ROOT = Path(__file__).resolve().parents[1] / "examples/xiaohongshu/comments_to_insights"


def write_csv(path, rows, fields=("note_id", "comment_id", "content")):
    with path.open("w", encoding="utf-8-sig", newline="") as file:
        writer = csv.writer(file)
        writer.writerow(fields)
        writer.writerows(rows)


def test_saved_page_to_analysis_counts_unique_ids_and_keeps_text(tmp_path):
    page = json.loads((ROOT / "response.example.json").read_text())
    page["data"]["data"]["comments"][0]["user"] = {
        "nickname": "private-author-sentinel",
        "userid": "private-user-id-sentinel",
    }
    source, exported, output = (
        tmp_path / name for name in ("page.json", "page.csv", "analysis.json")
    )
    source.write_text(json.dumps(page, ensure_ascii=False))
    original = source.read_bytes()
    assert export_comments(source, exported) == 13
    csv_original = exported.read_bytes()

    prepared = prepare_comments(exported, output)

    assert prepared["coverage"] == {
        "rows_received": 13,
        "unique_comments": 12,
        "duplicate_rows": 1,
        "with_text": 10,
        "without_text": 2,
    }
    assert prepared["note_id"] == "synthetic-note-pillow"
    assert len(prepared["comments"]) == 12
    assert (
        prepared["comments"][0]["content"]
        == page["data"]["data"]["comments"][0]["content"]
    )
    assert "private-author-sentinel" not in output.read_text()
    assert "private-user-id-sentinel" not in output.read_text()
    assert json.loads(output.read_text()) == prepared
    assert source.read_bytes() == original
    assert exported.read_bytes() == csv_original


def test_same_text_with_different_ids_is_not_deduplicated(tmp_path):
    source, output = tmp_path / "page.csv", tmp_path / "analysis.json"
    text = '原文,"引号"\n保留换行'
    write_csv(source, [("note", "one", text), ("note", "two", text)])
    result = prepare_comments(source, output)
    assert result["coverage"]["unique_comments"] == 2
    assert [row["content"] for row in result["comments"]] == [text, text]


@pytest.mark.parametrize(
    "rows",
    [
        [("note", "", "text")],
        [("", "one", "text")],
        [("note", "one", "text"), ("other", "two", "text")],
        [("note", "one", "text"), ("note", "one", "changed")],
        [("note", "one")],
        [("note", "one", "text", "extra")],
    ],
)
def test_invalid_input_never_creates_a_partial_output(tmp_path, rows):
    source, output = tmp_path / "page.csv", tmp_path / "analysis.json"
    write_csv(source, rows)
    with pytest.raises(ValueError):
        prepare_comments(source, output)
    assert not output.exists()


@pytest.mark.parametrize(
    "fields", [("content",), ("note_id", "comment_id", "content", "content")]
)
def test_missing_or_duplicate_headers_are_rejected(tmp_path, fields):
    source, output = tmp_path / "page.csv", tmp_path / "analysis.json"
    write_csv(source, [], fields)
    with pytest.raises(ValueError):
        prepare_comments(source, output)
    assert not output.exists()


def test_explicit_empty_export_has_zero_coverage(tmp_path):
    source, output = tmp_path / "page.csv", tmp_path / "analysis.json"
    write_csv(source, [])
    result = prepare_comments(source, output)
    assert result["note_id"] is None
    assert result["comments"] == []
    assert set(result["coverage"].values()) == {0}


def test_existing_output_is_preserved_and_cli_reports_failure(
    tmp_path, monkeypatch, capsys
):
    source, output = tmp_path / "page.csv", tmp_path / "analysis.json"
    write_csv(source, [("note", "one", "text")])
    output.write_text("existing")
    monkeypatch.setattr(
        sys, "argv", ["prepare", "--input", str(source), "--output", str(output)]
    )
    assert main() == 1
    assert output.read_text() == "existing"
    assert "Preparation failed" in capsys.readouterr().err


def test_malformed_quoted_csv_reports_failure_without_output(
    tmp_path, monkeypatch, capsys
):
    source, output = tmp_path / "page.csv", tmp_path / "analysis.json"
    source.write_text('note_id,comment_id,content\nnote,one,"unfinished\n')
    monkeypatch.setattr(
        sys, "argv", ["prepare", "--input", str(source), "--output", str(output)]
    )
    assert main() == 1
    assert not output.exists()
    assert "unfinished" not in capsys.readouterr().err


@pytest.mark.parametrize(
    ("language", "source_name"),
    [("", "response.example.en.json"), (".zh-CN", "response.example.json")],
)
def test_report_quotes_and_comment_references_match_synthetic_source(
    language, source_name
):
    page = json.loads((ROOT / source_name).read_text())
    comments = {row["id"]: row["content"] for row in page["data"]["data"]["comments"]}
    report = (ROOT / f"report.example{language}.md").read_text()
    definitions = dict(
        re.findall(r"^\[\^(synthetic-c\d{2})\]: (.+)$", report, re.MULTILINE)
    )
    references = set(re.findall(r"\[\^(synthetic-c\d{2})\](?!:)", report))
    assert (
        references == set(definitions) == {f"synthetic-c{i:02d}" for i in range(1, 10)}
    )
    assert all(
        quote == comments[comment_id] for comment_id, quote in definitions.items()
    )


@pytest.mark.parametrize(
    ("language", "source_name"),
    [("", "response.example.en.json"), (".zh-CN", "response.example.json")],
)
def test_published_bilingual_outputs_are_exact_recipe_results(
    tmp_path, language, source_name
):
    source = ROOT / source_name
    original = source.read_bytes()
    csv_output, analysis_output = tmp_path / "comments.csv", tmp_path / "analysis.json"
    assert export_comments(source, csv_output) == 13
    payload = prepare_comments(csv_output, analysis_output)
    assert source.read_bytes() == original
    assert (
        csv_output.read_bytes()
        == (ROOT / f"comments.example{language}.csv").read_bytes()
    )
    assert (
        analysis_output.read_bytes()
        == (ROOT / f"analysis.example{language}.json").read_bytes()
    )
    assert payload["coverage"] == {
        "rows_received": 13,
        "unique_comments": 12,
        "duplicate_rows": 1,
        "with_text": 10,
        "without_text": 2,
    }
    with csv_output.open(encoding="utf-8-sig", newline="") as file:
        rows = list(csv.DictReader(file))
    assert len(rows) == 13
    assert not any(row["author_name"] or row["author_id"] for row in rows)
    assert {row["comment_id"] for row in rows} == {
        row["comment_id"] for row in payload["comments"]
    }
    if not language:
        assert not re.search(r"[\u4e00-\u9fff]", source.read_text())
    image = ROOT.parents[2] / f"assets/screenshots/xhs-comments-insights{language}.png"
    png = image.read_bytes()
    assert png[:8] == b"\x89PNG\r\n\x1a\n"
    assert struct.unpack(">II", png[16:24]) == (1280, 1100)
