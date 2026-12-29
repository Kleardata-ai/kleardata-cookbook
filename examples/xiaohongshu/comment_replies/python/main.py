"""Read one page of replies under an explicitly selected Xiaohongshu comment."""

from examples.xiaohongshu._shared.python_request import run


def main() -> int:
    """Read replies with the original note and parent comment identities."""
    return run("replies")


if __name__ == "__main__":
    raise SystemExit(main())
