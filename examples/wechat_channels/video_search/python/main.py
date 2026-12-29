"""Send one bounded wechat_channels video_search request from the repository root."""

from examples._shared.python_request import run


def main() -> int:
    """Preserve the response, original request identity and explicit budget."""
    return run("channels_search")


if __name__ == "__main__":
    raise SystemExit(main())
