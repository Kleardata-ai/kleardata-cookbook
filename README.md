<p align="center">
  <a href="https://kleardata.ai/"><img src="assets/kleardata-icon.svg" alt="KlearData" width="72" height="72"></a>
</p>

<h1 align="center">KlearData Cookbook</h1>

<p align="center"><strong>Platform data for applications and AI agents.</strong></p>

<p align="center">
  <a href="https://github.com/Kleardata-ai/kleardata-cookbook/actions/workflows/ci.yml"><img src="https://github.com/Kleardata-ai/kleardata-cookbook/actions/workflows/ci.yml/badge.svg?branch=main" alt="Cookbook CI"></a>
  <a href="CONTRIBUTING.md"><img src="https://img.shields.io/badge/Python-3.12%2B-3776AB?logo=python&logoColor=white" alt="Python 3.12 or newer"></a>
  <a href="CONTRIBUTING.md"><img src="https://img.shields.io/badge/Node.js-22%2B-5FA04E?logo=nodedotjs&logoColor=white" alt="Node.js 22 or newer"></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/License-MIT-16212A" alt="MIT License"></a>
</p>

<p align="center">
  <a href="README.zh-CN.md">简体中文</a> ·
  <a href="https://kleardata.ai/">Website</a> ·
  <a href="https://docs.kleardata.ai/api">API docs</a> ·
  <a href="https://docs.kleardata.ai/agent">Agent guide</a> ·
  <a href="https://dashboard.kleardata.ai/">Dashboard</a> ·
  <a href="postman/README.md">Postman</a>
</p>

[KlearData](https://kleardata.ai/) provides queryable, verifiable platform data
for applications, agents and research teams. Use the API in an application or
workflow, connect your own agent through MCP, or work from the terminal with CLI.

This Cookbook turns those entrypoints into bounded, runnable examples. Current
recipes cover **Xiaohongshu / Rednote, Douyin, Kuaishou and WeChat Channels** with
Python, Node.js and cURL, plus API Key / OAuth setup, Postman requests, CSV exports
and analysis preparation. Explore the [official data catalog](https://kleardata.ai/data)
for the product’s wider commerce, social and open-web coverage.

![Douyin offline example output with synthetic data: 3 unique videos, 4 search/detail snapshot rows in videos.csv, the Python run summary, and an analysis-input.json excerpt.](assets/screenshots/douyin-offline-demo.png)

Output preview from an actual [offline demo](quickstarts/offline.md) run using
synthetic fixtures: **3 unique videos, 4 snapshot rows**, CSV and analysis input.
No API call or Credits spent. The command below reproduces the English files.
Synthetic content is localized for each README; live API responses retain their original language.
[View full-size](assets/screenshots/douyin-offline-demo.png).

## Try it in 5 minutes — no API key

Download the whole repository and run from its root with **Python 3.12+** in a
macOS/Linux terminal. This local demo uses synthetic data and the standard
library: no account, dependencies, API calls or Credits are needed.

```sh
DEMO_DIR="$(mktemp -d)"
python3 -m examples.douyin.keyword_to_video.python.main \
  --search examples/douyin/keyword_to_video/search.example.en.json \
  --detail examples/douyin/keyword_to_video/detail.example.en.json \
  --keyword 'robot vacuum' --output "$DEMO_DIR/results"
printf '%s\n' "$DEMO_DIR/results"
```

The printed directory contains `videos.csv` (**4 snapshot rows, 3 unique videos**)
and `analysis-input.json`. The selected detail is a second snapshot of one video.
Each run chooses a new temporary directory. See the [offline quickstart](quickstarts/offline.md)
for setup, expected coverage and the next step.

## Choose a workflow

| Your goal | Start with | What you get |
| --- | --- | --- |
| Prepare short-video content research | [Douyin keyword → videos → detail](examples/douyin/keyword_to_video/) | Snapshot CSV and cited analysis input |
| Understand customer needs from comments | [Saved comments → insights](examples/xiaohongshu/comments_to_insights/) | Bilingual CSV/JSON, cited reports and result images |
| Explore four platforms without writing code | [Postman starter](postman/README.md) | 10 requests, synthetic Examples and a blank environment |

Each workflow links its verification scope. The offline demos use synthetic data;
live API requests require credentials and a separately reviewed Credits budget.

## Start here

| I want to… | Start with |
| --- | --- |
| Call KlearData from a program | [REST quickstart](quickstarts/rest.md) |
| Import requests into Postman | [Public workspace](https://www.postman.com/tqt-123-s-team/workspace/kleardata-api-cookbook) · [setup guide](postman/README.md) |
| Connect an AI assistant | [MCP quickstart](quickstarts/mcp.md) |
| Use terminal commands | [CLI quickstart](quickstarts/cli.md) |

![Postman public Collection viewed while signed out, showing all 10 requests across four platforms and a saved synthetic Xiaohongshu search response with no environment selected.](assets/screenshots/postman-starter.png)

Explore the [Postman starter](postman/README.md) without writing code. This signed-out
view shows the four-platform request list and a saved synthetic Example. The displayed
status and Credits are sample values; no API request was sent for this screenshot.
[View full-size](assets/screenshots/postman-starter.png).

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
| [Saved comments → user needs and content ideas](examples/xiaohongshu/comments_to_insights/) | Python preparation; English/Chinese AI prompts | [Locally verified; synthetic report](docs/acceptance/xiaohongshu-comments-case-2027-01-02.md) |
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

## Official resources and support

| Resource | Use it for |
| --- | --- |
| [Data catalog](https://kleardata.ai/data) | Source coverage, data objects and current limits |
| [API product](https://kleardata.ai/products/api) · [API documentation](https://docs.kleardata.ai/api) | Applications, reports and automated workflows |
| [MCP / CLI product](https://kleardata.ai/products/mcp-cli) · [Agent guide](https://docs.kleardata.ai/agent) | Agent setup, authorization and tool use |
| [Research](https://kleardata.ai/research) · [Guides and tutorials](https://kleardata.ai/blog) | Published studies, evidence and data methods |
| [Pricing](https://kleardata.ai/pricing) · [Dashboard](https://dashboard.kleardata.ai/) | Current plans, access and account setup |
| [Discord](https://discord.gg/Dh9dtecpYE) · [support@kleardata.ai](mailto:support@kleardata.ai) | Product questions and account support |

For an example of the research approach, see the official
[new-product opportunity study](https://kleardata.ai/research/market-research-new-product-development).
Product descriptions and resource links were checked against the official
[website](https://kleardata.ai/) and [documentation index](https://docs.kleardata.ai/llms.txt)
on **2026-12-31**. Current coverage, prices and access requirements remain in those sources.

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
