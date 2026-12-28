"""Export a saved comments page to spreadsheet-safe CSV without network access."""

from __future__ import annotations

import argparse
import csv
import io
import json
import sys
from pathlib import Path

FIELDS = (
    "request_id",
    "note_id",
    "comment_id",
    "content",
    "author_name",
    "author_id",
    "like_count",
    "reply_count",
    "timestamp",
)


def _cell(value: object) -> str:
    """Keep optional scalar values while preventing spreadsheet formula execution."""
    if value is None:
        return ""
    if type(value) not in (str, int):
        raise TypeError("Expected a string, integer or null field")
    text = str(value)
    if text.startswith(("\t", "\r", "\n")) or text.lstrip(" \t\r\n\ufeff").startswith(
        ("=", "+", "-", "@")
    ):
        return "'" + text
    return text


def export_comments(source: Path, output: Path) -> int:
    """Export one explicit comments array; reject missing/corrupt data and overwrites.

    Returns:
        The number of comments exported, including zero for a valid empty page.

    Raises:
        ValueError: The saved result is not a confirmed comments response.
        TypeError: The saved business data has an invalid shape or field type.
        OSError: Reading or exclusive output creation failed.
    """
    payload = json.loads(source.read_text(encoding="utf-8"))
    if not isinstance(payload, dict) or "error" in payload:
        raise ValueError("Expected a saved successful result")
    meta = payload.get("meta")
    if (
        not isinstance(meta, dict)
        or meta.get("api_name") != "social.xhs.note.comments"
        or not isinstance(meta.get("request_id"), str)
        or not meta["request_id"]
        or type(meta.get("credits_charged")) is not int
        or meta["credits_charged"] < 0
    ):
        raise ValueError("Missing comments identity or settlement metadata")
    data = payload.get("data")
    inner = data.get("data") if isinstance(data, dict) else None
    comments = inner.get("comments") if isinstance(inner, dict) else None
    if not isinstance(comments, list):
        raise TypeError("An explicit comments array is required; missing is not empty")

    buffer = io.StringIO(newline="")
    writer = csv.writer(buffer)
    writer.writerow(FIELDS)
    for comment in comments:
        if not isinstance(comment, dict):
            raise TypeError("Invalid comment record")
        user = comment.get("user")
        if user is None:
            user = {}
        if not isinstance(user, dict):
            raise TypeError("Invalid author record")
        writer.writerow(
            [
                _cell(value)
                for value in (
                    meta["request_id"],
                    comment.get("note_id"),
                    comment.get("id"),
                    comment.get("content"),
                    user.get("nickname"),
                    user.get("userid"),
                    comment.get("like_count"),
                    comment.get("sub_comment_count"),
                    comment.get("time"),
                )
            ]
        )
    # Validate the entire page before creating a file; never replace an existing export.
    with output.open("x", encoding="utf-8-sig", newline="") as destination:
        destination.write(buffer.getvalue())
    return len(comments)


def main() -> int:
    """Read a local saved response and create a new CSV file."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    try:
        count = export_comments(args.input, args.output)
    except (OSError, TypeError, ValueError):
        print(
            "Export failed: use a valid saved comments page and a new output filename.",
            file=sys.stderr,
        )
        return 1
    print(
        f"Exported {count} comments. Original JSON unchanged; no API call was made.",
        file=sys.stderr,
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
