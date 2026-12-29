"""Send one bounded public API request for a cookbook recipe."""

from __future__ import annotations

import argparse
import asyncio
import json
import os
import re
import sys
from pathlib import Path
from typing import Any, Literal

import httpx

Operation = Literal["search", "detail", "comments", "douyin_search", "douyin_detail"]
_CONTRACTS: dict[Operation, tuple[str, str, str]] = {
    "search": (
        "/v2/native/social/xhs/notes/search",
        "social.xhs.note.search.v2",
        "query",
    ),
    "detail": (
        "/v2/native/social/xhs/notes/detail",
        "social.xhs.note.detail.v2",
        "note_id",
    ),
    "comments": (
        "/v1/native/social/xhs/notes/comments",
        "social.xhs.note.comments",
        "note_id",
    ),
    "douyin_search": (
        "/v1/native/social/douyin/videos/search",
        "social.douyin.video.search",
        "keyword",
    ),
    "douyin_detail": (
        "/v1/native/social/douyin/videos/detail",
        "social.douyin.video.detail",
        "video_id",
    ),
}
PRODUCTION_ORIGINS = {"https://api.kleardata.ai", "https://api.kleardata.ai"}


async def _request_page(
    base_url: str,
    api_key: str,
    body: dict[str, Any],
    idempotency_key: str,
    operation: Operation,
) -> int:
    """Send one bounded request and preserve the response on standard output."""
    path, api_name, _ = _CONTRACTS[operation]
    try:
        async with (
            asyncio.timeout(130),
            httpx.AsyncClient(
                timeout=httpx.Timeout(125, connect=10),
                follow_redirects=False,
            ) as client,
        ):
            response = await client.post(
                base_url + path,
                json=body,
                headers={
                    "Authorization": "Bearer " + api_key,
                    "Idempotency-Key": idempotency_key,
                    "Accept": "application/json",
                },
            )
    except (httpx.TransportError, TimeoutError):
        print(
            "Outcome unknown: keep the original request and idempotency key. Check the original job before another paid request.",
            file=sys.stderr,
        )
        return 2

    print(response.text, flush=True)
    if response.status_code == 202:
        print(
            "Job pending: read the original result using status_url. Do not submit a new job.",
            file=sys.stderr,
        )
        return 2
    if response.status_code != 200:
        print(
            f"HTTP {response.status_code}: read error.code, hint and next_action before acting. No automatic retry was made.",
            file=sys.stderr,
        )
        return 1
    try:
        payload = response.json()
    except ValueError:
        print(
            "Invalid JSON response: outcome unconfirmed. Keep the original key and contact support.",
            file=sys.stderr,
        )
        return 2
    meta = payload.get("meta") if isinstance(payload, dict) else None
    if (
        not isinstance(meta, dict)
        or meta.get("api_name") != api_name
        or "data" not in payload
        or not isinstance(meta.get("request_id"), str)
        or not meta["request_id"]
        or type(meta.get("credits_charged")) is not int
        or not 0 <= meta["credits_charged"] <= body["max_credits"]
    ):
        print(
            "Response identity, structure or charge could not be verified. Keep the original key and saved response.",
            file=sys.stderr,
        )
        return 2
    return 0


def run(operation: Operation) -> int:
    """Read an explicit request and credentials, then return the documented exit code."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--input",
        type=Path,
        required=True,
        help="JSON file containing input and max_credits",
    )
    parser.add_argument(
        "--idempotency-key",
        required=True,
        help="Keep the same key for the same request; use a new key for a new page",
    )
    args = parser.parse_args()
    try:
        base_url = os.environ.get(
            "KLEARDATA_BASE_URL", "https://api.kleardata.ai"
        ).rstrip("/")
        api_key = os.environ["KLEARDATA_API_KEY"].strip()
        if base_url not in PRODUCTION_ORIGINS:
            raise ValueError("Use a documented production API origin")
        if not api_key or any(
            not 32 <= ord(char) <= 126 for char in api_key + args.idempotency_key
        ):
            raise ValueError("Set valid credentials and an idempotency key")
        if (
            not args.idempotency_key.strip()
            or not 1 <= len(args.idempotency_key) <= 128
        ):
            raise ValueError("Idempotency key must be 1-128 characters")
        body = json.loads(args.input.read_text(encoding="utf-8"))
        if (
            not isinstance(body, dict)
            or not isinstance(body.get("input"), dict)
            or type(body.get("max_credits")) is not int
            or not 0 <= body["max_credits"] <= 1_000_000_000
        ):
            raise ValueError(
                "Request needs input and an explicit non-negative integer max_credits"
            )
        field = _CONTRACTS[operation][2]
        value = body["input"].get(field)
        if (
            not isinstance(value, str)
            or not value.strip()
            or value.strip().startswith("REPLACE_WITH_")
        ):
            raise ValueError("Replace the required example input")
        if operation == "search" and len(value) > 200:
            raise ValueError("Search query exceeds 200 characters")
        if operation == "douyin_search" and len(value) > 100:
            raise ValueError("Douyin keyword exceeds 100 characters")
        if field == "video_id" and not re.fullmatch(r"[A-Za-z0-9_-]{1,64}", value):
            raise ValueError("Use an exact video ID, not a full or short URL")
    except (KeyError, OSError, ValueError) as error:
        print(
            f"Invalid request or configuration ({type(error).__name__}); check input, budget, origin and credentials.",
            file=sys.stderr,
        )
        return 1
    return asyncio.run(
        _request_page(base_url, api_key, body, args.idempotency_key, operation)
    )
