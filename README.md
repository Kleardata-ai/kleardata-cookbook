# KlearData Cookbook

<p align="center"><img src="assets/kleardata-icon.svg" alt="KlearData" width="64" height="64"></p>

[简体中文](README.zh-CN.md) · [API documentation](https://docs.kleardata.ai/) · [Dashboard](https://dashboard.kleardata.ai/)

Runnable recipes for getting and using data with KlearData. Choose a task, run a
bounded example, and keep the complete result for the next step.

## Try it in 5 minutes — no API key

Download the whole repository and run from its root with **Python 3.12+** in a
macOS/Linux terminal. This local demo uses synthetic data and the standard
library: no account, dependencies, API calls or Credits are needed.

```sh
DEMO_DIR="$(mktemp -d)"
python3 -m examples.douyin.keyword_to_video.python.main \
  --search examples/douyin/keyword_to_video/search.example.json \
  --detail examples/douyin/keyword_to_video/detail.example.json \
  --keyword '扫地机器人' --output "$DEMO_DIR/results"
printf '%s\n' "$DEMO_DIR/results"
```

The printed directory contains `videos.csv` (**4 snapshot rows, 3 unique videos**)
and `analysis-input.json`. The selected detail is a second snapshot of one video.
Each run chooses a new temporary directory. See the [offline quickstart](quickstarts/offline.md)
for setup, expected coverage and the next step.

## Start here

| I want to… | Start with |
| --- | --- |
| Call KlearData from a program | [REST quickstart](quickstarts/rest.md) |
| Import requests into Postman | [Public workspace](https://www.postman.com/tqt-123-s-team/workspace/kleardata-api-cookbook) · [setup guide](postman/README.md) |
| Connect an AI assistant | [MCP quickstart](quickstarts/mcp.md) |
| Use terminal commands | [CLI quickstart](quickstarts/cli.md) |

## Choose authentication

| Method | Use it for | Credential setup |
| --- | --- | --- |
| API Key | Your trusted backend, scripts or CI | Create a key in the Dashboard; no token refresh |
| OAuth | Apps acting with user consent; personal connections | Browser login and consent first, then refresh expiring tokens |

Both use the same business endpoints and consume Credits under the account's
permissions and applicable limits. Keep credentials private. See the
[full comparison and Python / Node.js examples](quickstarts/oauth.md) for usage
reporting, refresh and revocation differences.

## Find a task

| Task | Languages | Verification |
| --- | --- | --- |
| [Search notes by keyword (v2)](examples/xiaohongshu/note_search/) | Python, Node.js, cURL | [Live verified 2026-12-28](docs/acceptance/xiaohongshu-2026-12-28.md) |
| [Read one note (v2)](examples/xiaohongshu/note_detail/) | Python, Node.js, cURL | [Live verified 2026-12-28](docs/acceptance/xiaohongshu-2026-12-28.md) |
| [Get Xiaohongshu / RED note comments (v1)](examples/xiaohongshu/note_comments/) | Python, Node.js, cURL | [Pages 1–3 live verified 2026-12-29](docs/acceptance/xiaohongshu-comments-page3-2026-12-29.md) |
| [Bounded pagination](examples/xiaohongshu/pagination/) | Explicit Python/Node.js page steps | [Comments page 3 verified](docs/acceptance/xiaohongshu-comments-page3-2026-12-29.md) |
| [Export saved comments to CSV](examples/xiaohongshu/comments_to_csv/) | Python, no network | Offline tested |
| [Keyword → one note → comments → CSV](examples/xiaohongshu/keyword_to_comments/) | Composes the recipes above | [Live verified: 15 CSV rows](docs/acceptance/xiaohongshu-2026-12-28.md) |
| [Saved comments → user needs and content ideas](examples/xiaohongshu/comments_to_insights/) | Python preparation; English/Chinese AI prompts | [Locally verified; synthetic report](docs/acceptance/xiaohongshu-insights-2026-12-29.md) |
| [Search Douyin videos (v1)](examples/douyin/video_search/) | Python, Node.js, cURL | [Live accepted 2026-12-30](docs/acceptance/social-oauth-live-2026-12-30.md) |
| [Read a Douyin video (v1)](examples/douyin/video_detail/) | Python, Node.js, cURL | [Live accepted 2026-12-30](docs/acceptance/social-oauth-live-2026-12-30.md) |
| [Douyin keyword → videos → detail → CSV → content topics](examples/douyin/keyword_to_video/) | Python/Node.js retrieval; Python preparation | [Accepted on saved production results](docs/acceptance/douyin-content-workflow-2026-12-30.md) |
| [Search Kuaishou videos (v1)](examples/kuaishou/video_search/) | Python, Node.js, cURL | [Live accepted 2026-12-30](docs/acceptance/social-oauth-live-2026-12-30.md) |
| [Read a Kuaishou video (v2)](examples/kuaishou/video_detail/) | Python, Node.js, cURL | [Live accepted 2026-12-30](docs/acceptance/social-oauth-live-2026-12-30.md) |
| [Search within a WeChat Channel (v1)](examples/wechat_channels/video_search/) | Python, Node.js, cURL | [Live accepted 2026-12-30](docs/acceptance/social-oauth-live-2026-12-30.md) |
| [Read a WeChat Channels video (v1)](examples/wechat_channels/video_detail/) | Python, Node.js, cURL | [Live accepted 2026-12-30](docs/acceptance/social-oauth-live-2026-12-30.md) |

The API recipes use synthetic fixtures. The [live acceptance receipt](docs/acceptance/xiaohongshu-2026-12-28.md)
records the version-correct three-step run, same-key replay, saved-result reads,
and real local CSV export. A separate [two-page comments receipt](docs/acceptance/xiaohongshu-comments-pagination-2026-12-29.md)
records the first continuation; the [third-page receipt](docs/acceptance/xiaohongshu-comments-page3-2026-12-29.md)
records the next. These are dated, bounded observations.

## Connect your tools

| Tool | Guide scope | Cookbook acceptance |
| --- | --- | --- |
| [Claude](integrations/claude/) | Claude Code; remote connectors for Claude apps | Web analysis and MCP deferred |
| [OpenAI](integrations/openai/) | Codex; ChatGPT and API entrypoints distinguished | Guest text tested; manual report review required |
| [WorkBuddy](integrations/workbuddy/) | Connectors → Custom Connector | End-to-end pending |
| [TRAE](integrations/trae/) | Client-specific remote MCP requirements | Transport/authentication pending |
| [千问办公 / Qwen Work](integrations/qwen_office/) | Extensions → Connectors | End-to-end pending |
| [豆包工作 / Doubao Work](integrations/doubao_work/) | Local custom connector trial | Session/tool mounting pending |

These are setup guides, not claims that every client/version has been tested.
Each guide records its source and separates documented setup from observed results.

## How recipes work

Each recipe explains its goal, prerequisites, commands, expected output, budget,
pagination/recovery rules, and verification status. Language implementations live
under the same task and share request/response fixtures. Python is the primary
language; Node.js covers common application integrations. Java is added when a
specific use case needs it. cURL stays in the recipe guide.

API parameters, prices, and authentication contracts remain in the official docs.
Examples do not automatically retry, paginate, or switch services. Keep the original
idempotency key when recovering an uncertain request. Credentials and generated
responses stay local; committed fixtures contain synthetic data.

## Troubleshooting and feedback

Start with the [common problems and recovery index](docs/troubleshooting.md) for
local setup, authentication, Credits, pending tasks, timeouts and rate limits.
If the problem remains, [open an issue with the template](https://github.com/Kleardata-ai/kleardata-cookbook/issues/new?template=cookbook_issue.md)
and include versions, a minimal reproduction and sanitized errors.

## Development and contributions

Python 3.12+ and [uv](https://docs.astral.sh/uv/) run the Python checks. Node.js 22+
runs the JavaScript checks without installing npm dependencies.

```sh
uv sync --frozen --group dev
uv run --frozen python -m pytest -q
uv run --frozen ruff check .
uv run --frozen ruff format --check examples tests scripts
npm test
uv run --frozen python scripts/check_docs.py
```

The [Cookbook CI workflow](.github/workflows/ci.yml) runs these checks on every
pull request and on main with Python 3.12 and Node.js 22. It needs no API keys or
paid data calls. Local document checks cover JSON, inline link targets and shell
syntax; they do not fetch remote links or execute the examples.

Tests mock HTTP and do not make API purchases. See [CONTRIBUTING.md](CONTRIBUTING.md)
for the architecture, recipe template, language policy, and next stages.

## License

[MIT](LICENSE).
