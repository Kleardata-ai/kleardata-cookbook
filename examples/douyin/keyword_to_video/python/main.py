"""Turn one saved Douyin search page and one selected detail into local evidence."""

from __future__ import annotations

import argparse
import csv
import io
import json
import re
import sys
from pathlib import Path

from examples._shared.csv_export import csv_cell

FIELDS = (
    "snapshot",
    "request_id",
    "video_id",
    "description",
    "published_at_unix",
    "share_url",
    "like_count",
    "comment_count",
    "share_count",
    "collect_count",
    "play_count",
)
COUNTS = {
    "digg_count": "like_count",
    "comment_count": "comment_count",
    "share_count": "share_count",
    "collect_count": "collect_count",
    "play_count": "play_count",
}


def _read_result(path: Path, operation: str) -> tuple[dict, dict, dict]:
    payload = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(payload, dict) or "error" in payload:
        raise ValueError("Use a saved successful response")
    meta = payload.get("meta")
    if (
        not isinstance(meta, dict)
        or meta.get("api_name") != "social.douyin.video." + operation
        or not isinstance(meta.get("request_id"), str)
        or not meta["request_id"].strip()
        or type(meta.get("credits_charged")) is not int
        or meta["credits_charged"] < 0
    ):
        raise ValueError("Missing operation, request identity or settlement metadata")
    business = payload.get("data")
    inner = business.get("data") if isinstance(business, dict) else None
    if not isinstance(inner, dict):
        raise TypeError("Missing business data; this is not an empty page")
    if "code" in business and (
        type(business["code"]) is not int or business["code"] != 200
    ):
        raise ValueError("Business response is not confirmed successful")
    if "status_code" in inner and (
        type(inner["status_code"]) is not int or inner["status_code"] != 0
    ):
        raise ValueError("Business response is not confirmed successful")
    request = {key: meta[key] for key in ("api_name", "request_id", "credits_charged")}
    return inner, business, request


def _number(value: object) -> int | None:
    if value is not None and (type(value) is not int or value < 0):
        raise ValueError("Use non-negative integer metrics or null")
    return value


def _video(record: object, snapshot: str, request_id: str) -> dict:
    if not isinstance(record, dict):
        raise TypeError("Invalid video record")
    video_id = record.get("aweme_id")
    if not isinstance(video_id, str) or not re.fullmatch(
        r"[A-Za-z0-9_-]{1,64}", video_id
    ):
        raise ValueError("An exact string video ID is required")
    for key in ("desc", "share_url"):
        if record.get(key) is not None and not isinstance(record[key], str):
            raise ValueError("Invalid optional video text")
    stats = record.get("statistics")
    if stats is None:
        stats = {}
    if not isinstance(stats, dict) or stats.get("aweme_id", video_id) != video_id:
        raise ValueError("Invalid statistics or mismatched video ID")
    return {
        "snapshot": snapshot,
        "request_id": request_id,
        "video_id": video_id,
        "description": record.get("desc"),
        "published_at_unix": _number(record.get("create_time")),
        "share_url": record.get("share_url"),
        **{target: _number(stats.get(source)) for source, target in COUNTS.items()},
    }


def read_search(search: Path, keyword: str) -> tuple[list[dict], dict, dict]:
    """Read a single supported search snapshot and its original request identity."""
    if not isinstance(keyword, str) or not keyword.strip() or len(keyword) > 100:
        raise ValueError("Use the original nonblank keyword, up to 100 characters")
    inner, business, search_request = _read_result(search, "search")
    params = business.get("params")
    if params is not None and (
        not isinstance(params, dict) or params.get("keyword", keyword) != keyword
    ):
        raise ValueError("The keyword does not match the saved search")
    arrays = [
        (key, inner[key])
        for key in ("aweme_list", "data")
        if inner.get(key) is not None
    ]
    if len(arrays) != 1 or not isinstance(arrays[0][1], list):
        raise ValueError("Use one explicit supported search list; missing is not empty")
    layout, records = arrays[0]
    videos = []
    excluded = 0
    for record in records:
        if layout == "data":
            if not isinstance(record, dict):
                raise ValueError("Invalid search wrapper")
            if (
                record.get("type") == 6
                and record.get("doc_type") == 108
                and record.get("aweme_info") is None
                and record.get("aweme_list") is None
                and isinstance(record.get("related_word_list"), list)
            ):
                excluded += 1
                continue
            record = record.get("aweme_info")
        videos.append(_video(record, "search", search_request["request_id"]))
    if len({video["video_id"] for video in videos}) != len(videos):
        raise ValueError("Duplicate video IDs make this page ambiguous")
    with_text = sum(bool((row["description"] or "").strip()) for row in videos)
    return (
        videos,
        search_request,
        {
            "search_records": len(records),
            "excluded_related_search_cards": excluded,
            "unique_videos": len(videos),
            "search_with_description": with_text,
            "search_without_description": len(videos) - with_text,
        },
    )


def prepare(search: Path, detail: Path | None, keyword: str, output: Path) -> dict:
    """Validate saved snapshots, then create a new CSV/analysis bundle without I/O to APIs."""
    videos, search_request, coverage = read_search(search, keyword)
    identities = {video["video_id"] for video in videos}
    selected = detail_request = None
    if videos:
        if detail is None:
            raise ValueError("Supply one selected detail for a nonempty page")
        inner, _, detail_request = _read_result(detail, "detail")
        selected = _video(
            inner.get("aweme_detail"), "detail", detail_request["request_id"]
        )
        if (
            selected["video_id"] not in identities
            or detail_request["request_id"] == search_request["request_id"]
        ):
            raise ValueError(
                "The detail must match one searched video and its own request"
            )
    elif detail is not None:
        raise ValueError("An empty page cannot select a detail")
    rows = videos + ([selected] if selected is not None else [])
    evidence = {
        "scope": "one_search_page_up_to_one_detail",
        "keyword": keyword,
        "requests": {"search": search_request, "detail": detail_request},
        "coverage": {
            **coverage,
            "selected_details": int(selected is not None),
            "snapshot_rows": len(rows),
        },
        "search_videos": videos,
        "selected_detail": selected,
    }
    buffer = io.StringIO(newline="")
    writer = csv.writer(buffer)
    writer.writerow(FIELDS)
    writer.writerows([csv_cell(row[field]) for field in FIELDS] for row in rows)
    serialized = json.dumps(evidence, ensure_ascii=False, indent=2) + "\n"
    output.mkdir(mode=0o700)
    try:
        (output / "videos.csv").write_text(buffer.getvalue(), encoding="utf-8-sig")
        (output / "analysis-input.json").write_text(serialized, encoding="utf-8")
    except OSError:
        for name in ("videos.csv", "analysis-input.json"):
            (output / name).unlink(missing_ok=True)
        output.rmdir()
        raise
    return evidence


def main() -> int:
    """Validate saved Douyin snapshots and create local analysis files."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--search", type=Path, required=True)
    parser.add_argument("--detail", type=Path)
    parser.add_argument("--keyword", required=True)
    parser.add_argument(
        "--output",
        type=Path,
        required=True,
        help="New directory with an existing parent",
    )
    args = parser.parse_args()
    try:
        evidence = prepare(args.search, args.detail, args.keyword, args.output)
    except (OSError, TypeError, ValueError, csv.Error):
        print(
            "Preparation failed: check saved results, selected identity, keyword and a new output directory.",
            file=sys.stderr,
        )
        return 1
    counts = evidence["coverage"]
    print(
        f"Prepared {counts['unique_videos']} unique videos and {counts['selected_details']} detail snapshot. "
        "Original JSON unchanged; no API call was made.",
        file=sys.stderr,
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
