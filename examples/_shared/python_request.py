"""Send one bounded public API request for a cookbook recipe."""

from __future__ import annotations

import argparse
import asyncio
import json
import math
import os
import re
import sys
import time
from pathlib import Path
from typing import Any, Literal

import httpx

Operation = Literal[
    "search",
    "detail",
    "comments",
    "douyin_search",
    "douyin_detail",
    "kuaishou_search",
    "kuaishou_detail",
    "channels_search",
    "channels_detail",
]
_CONTRACTS: dict[Operation, tuple[str, str, tuple[str, ...]]] = {
    "search": (
        "/v2/native/social/xhs/notes/search",
        "social.xhs.note.search.v2",
        ("query",),
    ),
    "detail": (
        "/v2/native/social/xhs/notes/detail",
        "social.xhs.note.detail.v2",
        ("note_id",),
    ),
    "comments": (
        "/v1/native/social/xhs/notes/comments",
        "social.xhs.note.comments",
        ("note_id",),
    ),
    "douyin_search": (
        "/v1/native/social/douyin/videos/search",
        "social.douyin.video.search",
        ("keyword",),
    ),
    "douyin_detail": (
        "/v1/native/social/douyin/videos/detail",
        "social.douyin.video.detail",
        ("video_id",),
    ),
    "kuaishou_search": (
        "/v1/native/social/kuaishou/videos/search",
        "social.kuaishou.video.search",
        ("keyword",),
    ),
    "kuaishou_detail": (
        "/v2/native/social/kuaishou/videos/detail",
        "social.kuaishou.video.detail.v2",
        ("photo_id",),
    ),
    "channels_search": (
        "/v1/native/social/wechat-channels/videos/search",
        "social.wechat_channels.video.search",
        ("username", "keyword"),
    ),
    "channels_detail": (
        "/v1/native/social/wechat-channels/videos/detail",
        "social.wechat_channels.video.detail",
        (),
    ),
}
PRODUCTION_ORIGIN = "https://api.kleardata.ai"


def read_oauth_record(path: Path) -> dict[str, Any]:
    """Read a KlearData token pair without refreshing or printing credentials."""
    record = json.loads(path.read_text(encoding="utf-8"))
    if (
        not isinstance(record, dict)
        or record.get("api_origin") != PRODUCTION_ORIGIN
        or any(
            not isinstance(record.get(field), str)
            or not record[field]
            or any(not 33 <= ord(c) <= 126 for c in record[field])
            for field in ("client_id", "access_token", "refresh_token")
        )
        or type(record.get("expires_at")) not in (int, float)
        or not math.isfinite(record["expires_at"])
    ):
        raise ValueError("Invalid KlearData OAuth record")
    return record


def bearer_token() -> str:
    """Choose exactly one explicit credential source before a paid request."""
    api_key = os.environ.get("KLEARDATA_API_KEY", "").strip()
    token_file = os.environ.get("KLEARDATA_OAUTH_TOKEN_FILE", "").strip()
    if bool(api_key) == bool(token_file):
        raise ValueError("Choose an API Key or OAuth token file")
    if token_file:
        record = read_oauth_record(Path(token_file))
        if record["expires_at"] <= time.time() + 60:
            raise ValueError("Run the OAuth quickstart to refresh before submitting")
        return record["access_token"]
    return api_key


def _validate_channels_input(operation: Operation, inputs: dict[str, Any]) -> None:
    """Validate finder search context or at least one published detail reference."""
    if "raw" in inputs and type(inputs["raw"]) is not bool:
        raise ValueError("raw must be a JSON boolean")
    if operation == "channels_search":
        username = inputs["username"]
        if len(username) > 256 or not re.fullmatch(r"v2_[0-9a-fA-F]+@finder", username):
            raise ValueError("Use the exact finder username")
        cursor = inputs.get("cursor")
        if cursor is not None and (not isinstance(cursor, str) or len(cursor) > 4096):
            raise ValueError("Use the returned opaque cursor")
        return
    patterns = {
        "object_id": (r"[0-9]*", 32),
        "object_nonce_id": (r"[0-9]*", 32),
        "export_id": (r"(?:export/.+)?", 2048),
        "share_url": (
            r"(?:https?://weixin\.qq\.com/sph/[A-Za-z0-9]+/?(?:\?[^\s#]*)?(?:#[^\s]*)?)?",
            256,
        ),
    }
    for field, (pattern, limit) in patterns.items():
        value = inputs.get(field, "")
        if (
            not isinstance(value, str)
            or len(value) > limit
            or not re.fullmatch(pattern, value)
        ):
            raise ValueError("Invalid Channels detail reference")
    if not any(inputs.get(field) for field in ("object_id", "export_id", "share_url")):
        raise ValueError("Supply an object ID, export reference or share URL")


async def _request_page(
    base_url: str,
    token: str,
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
                    "Authorization": "Bearer " + token,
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
        token = bearer_token()
        if base_url != PRODUCTION_ORIGIN:
            raise ValueError("Use a documented production API origin")
        if not token or any(
            not 32 <= ord(char) <= 126 for char in token + args.idempotency_key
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
        fields = _CONTRACTS[operation][2]
        inputs = body["input"]
        for field in fields:
            value = inputs.get(field)
            if (
                not isinstance(value, str)
                or not value.strip()
                or value.strip().startswith("REPLACE_WITH_")
            ):
                raise ValueError("Replace the required example input")
        if operation == "search" and len(inputs["query"]) > 200:
            raise ValueError("Search query exceeds 200 characters")
        if "keyword" in fields and len(inputs["keyword"]) > 100:
            raise ValueError("Keyword exceeds 100 characters")
        if "video_id" in fields and not re.fullmatch(
            r"[A-Za-z0-9_-]{1,64}", inputs["video_id"]
        ):
            raise ValueError("Use an exact video ID, not a full or short URL")
        if operation in {"channels_search", "channels_detail"}:
            _validate_channels_input(operation, inputs)
    except (KeyError, OSError, ValueError) as error:
        print(
            f"Invalid request or configuration ({type(error).__name__}); check input, budget, origin and credentials.",
            file=sys.stderr,
        )
        return 1
    return asyncio.run(
        _request_page(base_url, token, body, args.idempotency_key, operation)
    )
