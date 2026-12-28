"""Run the Xiaohongshu note comments recipe from the repository root."""

from examples.xiaohongshu._shared.python_request import run


def main() -> int:
    """Send one explicit request using the common budget and recovery rules."""
    return run("comments")


if __name__ == "__main__":
    raise SystemExit(main())
