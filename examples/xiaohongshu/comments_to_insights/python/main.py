"""Prepare one exported comments page for cited analysis without network access."""

from __future__ import annotations

import argparse
import csv
import json
import sys
from pathlib import Path


def prepare_comments(source: Path, output: Path) -> dict:
    """Keep comment text and IDs, count coverage, and reject conflicting duplicates."""
    comments = {}
    note_id = None
    rows_received = 0
    with source.open(encoding="utf-8-sig", newline="") as file:
        reader = csv.DictReader(file, strict=True)
        fields = reader.fieldnames
        if (
            not fields
            or len(fields) != len(set(fields))
            or not {"note_id", "comment_id", "content"}.issubset(fields)
        ):
            raise ValueError("Missing or ambiguous CSV columns")
        for row in reader:
            if None in row or any(row[field] is None for field in fields):
                raise ValueError("Malformed CSV row")
            current_note, comment_id = row["note_id"], row["comment_id"]
            if not current_note.strip() or not comment_id.strip():
                raise ValueError("Comment and note identities are required")
            if note_id is not None and current_note != note_id:
                raise ValueError("Use one note's saved page")
            note_id = current_note
            rows_received += 1
            content = row["content"]
            if comment_id in comments and comments[comment_id] != content:
                raise ValueError("Conflicting text for the same comment ID")
            comments[comment_id] = content

    with_text = sum(bool(content.strip()) for content in comments.values())
    payload = {
        "scope": "one_saved_comments_page",
        "note_id": note_id,
        "coverage": {
            "rows_received": rows_received,
            "unique_comments": len(comments),
            "duplicate_rows": rows_received - len(comments),
            "with_text": with_text,
            "without_text": len(comments) - with_text,
        },
        "comments": [
            {"comment_id": comment_id, "content": content}
            for comment_id, content in comments.items()
        ],
    }
    with output.open("x", encoding="utf-8") as file:
        file.write(json.dumps(payload, ensure_ascii=False, indent=2) + "\n")
    return payload


def main() -> int:
    """Prepare one local comments CSV and report its coverage."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    try:
        payload = prepare_comments(args.input, args.output)
    except (OSError, ValueError, csv.Error):
        print(
            "Preparation failed: use an exported CSV for one note with stable IDs and a new output filename.",
            file=sys.stderr,
        )
        return 1
    counts = payload["coverage"]
    print(
        f"Prepared {counts['unique_comments']} unique comments; "
        f"{counts['with_text']} have text. No API call was made.",
        file=sys.stderr,
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
