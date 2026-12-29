"""Run the Douyin video_search recipe from the repository root."""

from examples._shared.python_request import run


def main() -> int:
    """Send one bounded request while preserving its original identity."""
    return run("douyin_search")


if __name__ == "__main__":
    raise SystemExit(main())
