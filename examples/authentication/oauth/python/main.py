"""Authorize a local KlearData client, refresh its token pair and read usage."""

import base64
import hashlib
import json
import os
import re
import secrets
import sys
import tempfile
import time
import urllib.parse
import webbrowser
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from typing import Any, Mapping

import httpx

sys.path.insert(0, str(Path(__file__).resolve().parents[4]))
from examples._shared.auth import PRODUCTION_ORIGIN, read_oauth_record

BASE = PRODUCTION_ORIGIN
TOKEN_FILE = Path(
    os.environ.get(
        "KLEARDATA_OAUTH_TOKEN_FILE",
        Path.home() / ".config/kleardata/cookbook-oauth.json",
    )
)


def request(
    path: str,
    *,
    data: Mapping[str, Any] | None = None,
    token: str | None = None,
    form: bool = False,
) -> dict[str, Any]:
    """Send one bounded OAuth protocol request without following redirects."""
    headers = {"Accept": "application/json"}
    if token:
        headers["Authorization"] = "Bearer " + token
    response = httpx.request(
        "POST" if data is not None else "GET",
        BASE + path,
        data=data if form else None,
        json=None if form else data,
        headers=headers,
        timeout=15,
        follow_redirects=False,
    )
    response.raise_for_status()
    return response.json()


def authorization_scope() -> str:
    """Read the service's single published scope without guessing permissions."""
    metadata = request("/.well-known/oauth-authorization-server")
    scopes = metadata.get("scopes_supported") if isinstance(metadata, dict) else None
    if (
        not isinstance(scopes, list)
        or len(scopes) != 1
        or not isinstance(scopes[0], str)
        or not re.fullmatch(r"[\x21\x23-\x5b\x5d-\x7e]+", scopes[0])
    ):
        raise ValueError(
            "Review the service's published OAuth scopes before authorizing"
        )
    return scopes[0]


def save_token(client_id: str, data: Mapping[str, Any]) -> dict[str, Any]:
    """Atomically save a validated access and refresh token pair."""
    if (
        not isinstance(data, dict)
        or not isinstance(data.get("token_type"), str)
        or data["token_type"].lower() != "bearer"
        or not all(
            isinstance(data.get(k), str)
            and data[k]
            and all(33 <= ord(c) <= 126 for c in data[k])
            for k in ("access_token", "refresh_token")
        )
        or type(data.get("expires_in")) is not int
        or data["expires_in"] <= 0
    ):
        raise ValueError("Invalid token response")
    record = {
        "api_origin": BASE,
        "client_id": client_id,
        "access_token": data["access_token"],
        "refresh_token": data["refresh_token"],
        "expires_at": time.time() + data["expires_in"],
    }
    # Replace the complete token pair before making another API request.
    TOKEN_FILE.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
    fd, temporary = tempfile.mkstemp(dir=TOKEN_FILE.parent, prefix=".kleardata-oauth-")
    try:
        with os.fdopen(fd, "w") as stream:
            os.fchmod(stream.fileno(), 0o600)
            json.dump(record, stream)
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(temporary, TOKEN_FILE)
    finally:
        Path(temporary).unlink(missing_ok=True)
    return record


def callback_result(path: str, state: str) -> dict[str, str | bool] | None:
    """Validate one loopback callback and return its single result."""
    try:
        parsed = urllib.parse.urlsplit(path)
    except ValueError:
        return None
    query = urllib.parse.parse_qs(parsed.query, keep_blank_values=True)
    returned = query.get("state", [])
    codes, errors = query.get("code", []), query.get("error", [])
    if (
        parsed.path != "/callback"
        or len(returned) != 1
        or not secrets.compare_digest(returned[0].encode(), state.encode())
        or not (
            (len(codes) == 1 and codes[0] and not errors)
            or (len(errors) == 1 and errors[0] and not codes)
        )
    ):
        return None
    return {"error": bool(errors), "code": codes[0] if codes else ""}


def login() -> dict[str, Any]:
    """Register a public PKCE client and complete one browser authorization."""
    scope = authorization_scope()
    state, verifier = secrets.token_urlsafe(32), secrets.token_urlsafe(64)
    challenge = (
        base64.urlsafe_b64encode(hashlib.sha256(verifier.encode()).digest())
        .rstrip(b"=")
        .decode()
    )
    result = {}

    class Callback(BaseHTTPRequestHandler):
        def setup(self) -> None:
            """Apply a short timeout to one loopback connection."""
            self.request.settimeout(5)
            super().setup()

        def log_message(self, *args: object) -> None:
            """Suppress callback URLs because they can contain authorization codes."""
            pass

        def do_GET(self) -> None:
            """Validate and acknowledge one browser callback."""
            value = callback_result(self.path, state)
            if value is None:
                self.send_response(400)
                self.end_headers()
                return
            result.update(value)
            self.send_response(200)
            self.end_headers()
            self.wfile.write(b"You can close this window and return to the program.")

    with HTTPServer(("127.0.0.1", 0), Callback) as server:
        redirect_uri = f"http://127.0.0.1:{server.server_port}/callback"
        client_id = request(
            "/register",
            data={
                "client_name": "KlearData Python example",
                "redirect_uris": [redirect_uri],
                "grant_types": ["authorization_code", "refresh_token"],
                "response_types": ["code"],
                "token_endpoint_auth_method": "none",
                "scope": scope,
            },
        )["client_id"]
        url = (
            BASE
            + "/authorize?"
            + urllib.parse.urlencode(
                {
                    "response_type": "code",
                    "client_id": client_id,
                    "redirect_uri": redirect_uri,
                    "scope": scope,
                    "resource": BASE + "/mcp",
                    "state": state,
                    "code_challenge": challenge,
                    "code_challenge_method": "S256",
                }
            )
        )
        print("Open this URL in your browser:\n" + url, flush=True)
        webbrowser.open(url)
        deadline = time.monotonic() + 180
        while not result and time.monotonic() < deadline:
            server.timeout = min(5, deadline - time.monotonic())
            server.handle_request()
    if not result:
        raise TimeoutError("Authorization callback timed out")
    if result["error"]:
        raise ValueError("Authorization was denied")
    return save_token(
        client_id,
        request(
            "/token",
            form=True,
            data={
                "grant_type": "authorization_code",
                "client_id": client_id,
                "code": result["code"],
                "redirect_uri": redirect_uri,
                "code_verifier": verifier,
                "resource": BASE + "/mcp",
            },
        ),
    )


def refresh(record: Mapping[str, Any]) -> dict[str, Any]:
    """Rotate the saved refresh token pair once."""
    return save_token(
        record["client_id"],
        request(
            "/token",
            form=True,
            data={
                "grant_type": "refresh_token",
                "client_id": record["client_id"],
                "refresh_token": record["refresh_token"],
                "resource": BASE + "/mcp",
            },
        ),
    )


def main() -> None:
    """Authorize or refresh a local client, then print account usage."""
    record = read_oauth_record(TOKEN_FILE) if TOKEN_FILE.exists() else login()
    if record["expires_at"] <= time.time() + 60:
        record = refresh(record)
    try:
        usage = request("/v1/usage", token=record["access_token"])
    except httpx.HTTPStatusError as error:
        if error.response is None or error.response.status_code != 401:
            raise
        record = refresh(record)
        usage = request("/v1/usage", token=record["access_token"])
    print(
        json.dumps(
            {
                k: usage[k]
                for k in (
                    "balance",
                    "wallet_balance",
                    "reserved_balance",
                    "refund_holds",
                )
            }
        )
    )


if __name__ == "__main__":
    try:
        main()
    except httpx.HTTPStatusError as error:
        status = error.response.status_code if error.response is not None else "unknown"
        print(
            f"HTTP {status}; see the tutorial's error guidance. Tokens were not logged.",
            file=sys.stderr,
        )
        sys.exit(1)
    except (OSError, ValueError, KeyError, httpx.RequestError, TimeoutError):
        print(
            "Network, callback or credential error; check the tutorial before retrying.",
            file=sys.stderr,
        )
        sys.exit(1)
