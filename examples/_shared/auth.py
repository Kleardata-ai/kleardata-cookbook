"""Load KlearData API Key and OAuth credentials for recipe clients."""

from __future__ import annotations

import json
import math
import os
import time
from pathlib import Path
from typing import Any

PRODUCTION_ORIGIN = "https://api.kleardata.ai"


def read_oauth_record(path: Path) -> dict[str, Any]:
    """Read and validate a KlearData token pair without logging credentials.

    Args:
        path: Private JSON token-file path.

    Returns:
        The validated token record.

    Raises:
        ValueError: If the record is malformed or belongs to another origin.
    """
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
    """Select one explicit API Key or unexpired OAuth token file.

    Returns:
        A bearer token suitable for one API request.

    Raises:
        ValueError: If credentials are missing, conflicting or expired.
    """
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
