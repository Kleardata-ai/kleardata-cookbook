# KlearData Cookbook

[简体中文](README.zh-CN.md) · [API documentation](https://docs.kleardata.ai/) · [Dashboard](https://dashboard.kleardata.ai/)

Runnable recipes for getting and using data with KlearData. Choose a task, run a
bounded example, and keep the complete result for the next step.

## Start here

| I want to… | Start with |
| --- | --- |
| Call KlearData from a program | [REST quickstart](quickstarts/rest.md) |
| Connect an AI assistant | [MCP quickstart](quickstarts/mcp.md) |
| Use terminal commands | [CLI quickstart](quickstarts/cli.md) |

## Find a task

| Task | Languages | Verification |
| --- | --- | --- |
| [Search notes by keyword (v2)](examples/xiaohongshu/note_search/) | Python, Node.js, cURL | [Live verified 2026-12-28](docs/acceptance/xiaohongshu-2026-12-28.md) |
| [Read one note (v2)](examples/xiaohongshu/note_detail/) | Python, Node.js, cURL | [Live verified 2026-12-28](docs/acceptance/xiaohongshu-2026-12-28.md) |
| [Get Xiaohongshu / RED note comments (v1)](examples/xiaohongshu/note_comments/) | Python, Node.js, cURL | [Pages 1–2 live verified 2026-12-29](docs/acceptance/xiaohongshu-comments-pagination-2026-12-29.md) |
| [Read comment replies (v1)](examples/xiaohongshu/comment_replies/) | Python, Node.js, cURL | [Offline tested; live blocked](docs/acceptance/xiaohongshu-pagination-replies-2026-12-28.md) |
| [Pagination and replies](examples/xiaohongshu/pagination_and_replies/) | Explicit page steps | [Search page 2 passed; comments/replies blocked](docs/acceptance/xiaohongshu-pagination-replies-2026-12-28.md) |
| [Export saved comments to CSV](examples/xiaohongshu/comments_to_csv/) | Python, no network | Offline tested |
| [Keyword → one note → comments → CSV](examples/xiaohongshu/keyword_to_comments/) | Composes the recipes above | [Live verified: 15 CSV rows](docs/acceptance/xiaohongshu-2026-12-28.md) |
| [Saved comments → user needs and content ideas](examples/xiaohongshu/comments_to_insights/) | Python preparation; English/Chinese AI prompts | [Locally verified; synthetic report](docs/acceptance/xiaohongshu-insights-2026-12-29.md) |

The API recipes use synthetic fixtures. The [live acceptance receipt](docs/acceptance/xiaohongshu-2026-12-28.md)
records the version-correct three-step run, same-key replay, saved-result reads,
and real local CSV export. A separate [two-page comments receipt](docs/acceptance/xiaohongshu-comments-pagination-2026-12-29.md)
records continuation verification. These are dated, bounded observations.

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

## Development and contributions

Python 3.12+ and [uv](https://docs.astral.sh/uv/) run the Python checks. Node.js 22+
runs the JavaScript checks without installing npm dependencies.

```sh
uv sync --frozen --group dev
uv run --frozen python -m pytest -q
uv run --frozen ruff check .
npm test
```

Tests mock HTTP and do not make API purchases. See [CONTRIBUTING.md](CONTRIBUTING.md)
for the architecture, recipe template, language policy, and next stages.

## License

[MIT](LICENSE).
