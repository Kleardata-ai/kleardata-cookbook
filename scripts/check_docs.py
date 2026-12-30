"""Check tracked JSON, local Markdown links and shell syntax without network I/O."""

from __future__ import annotations

import json
import re
import subprocess
from pathlib import Path
from urllib.parse import unquote, urlsplit

FENCES = re.compile(r"^```([^\n`]*)\n(.*?)^```[ \t]*$", re.MULTILINE | re.DOTALL)
# shortcut: inline links only; use a Markdown parser if reference links are adopted.
LINKS = re.compile(r'!?\[[^\]\n]*\]\((<[^>\n]+>|[^\s)]+)(?:[ \t]+"[^"\n]*")?\)')


def check_files(root: Path, paths: list[Path]) -> list[str]:
    """Return observable errors; shell examples are parsed but never executed."""
    errors = []
    root = root.resolve()
    for path in paths:
        text = path.read_text(encoding="utf-8")
        label = path.relative_to(root)
        if path.suffix == ".json":
            try:
                json.loads(text)
            except ValueError:
                errors.append(f"{label}: invalid JSON")
            continue
        for block in FENCES.finditer(text):
            if block[1].strip() not in {"sh", "bash", "shell"}:
                continue
            result = subprocess.run(
                ["bash", "-n"],
                check=False,
                input=block[2],
                text=True,
                capture_output=True,
                timeout=5,
            )
            if result.returncode:
                errors.append(f"{label}: invalid shell syntax")
        for match in LINKS.finditer(FENCES.sub("", text)):
            destination = urlsplit(match[1].strip("<>"))
            if destination.scheme or destination.netloc or not destination.path:
                continue
            target = (path.parent / unquote(destination.path)).resolve()
            if not target.is_relative_to(root) or not target.exists():
                errors.append(f"{label}: missing local link {match[1]}")
    return errors


def main() -> int:
    """Check tracked JSON, local links and shell syntax without network I/O."""
    root = Path(__file__).resolve().parents[1]
    tracked = subprocess.run(
        ["git", "ls-files", "-z", "--", "*.md", "*.json"],
        cwd=root,
        check=True,
        capture_output=True,
        text=True,
    )
    paths = [root / name for name in tracked.stdout.split("\0") if name]
    errors = check_files(root, paths)
    for error in errors:
        print(error)
    if errors:
        return 1
    print(f"Checked {len(paths)} tracked Markdown/JSON files; no network calls made.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
