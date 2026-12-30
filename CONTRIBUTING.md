# Contributing

[Cookbook](README.md) · [中文入口](README.zh-CN.md)

## Report a problem

Check the [troubleshooting index](docs/troubleshooting.md) or
[中文索引](docs/troubleshooting.zh-CN.md), then use the
[Cookbook issue template](.github/ISSUE_TEMPLATE/cookbook_issue.md).
Include versions and a minimal sanitized reproduction; keep credentials and
private result payloads out of public issues.

## Architecture

- `quickstarts/`: choose REST, MCP, or CLI and complete the first connection.
- `examples/<domain>/<task>/`: one concrete task and its expected output. Language
  implementations live in `python/` and, where justified, `nodejs/` or `java/`.
  API recipes reuse `examples/_shared/` request boundaries per language; run
  Python entrypoints with `python -m` from the repository root.
- `integrations/<client>/`: native client setup and observed compatibility.
- `postman/`: versioned request collections and blank environment templates;
  publish these files to a public workspace without maintaining a second source.
- `tests/`: behavior tests; shared HTTP cases and request/response fixtures are
  reused across languages.
- `templates/`: authoring templates, not recipes listed as ready to run.

Create a directory when its first useful content exists. Keep task paths stable;
do not organize the repository into parallel Python/JavaScript/Java copies.
Full API contracts, price tables, SDK implementations, and production operations
belong to their existing owners rather than this repository.

## Add a recipe

Copy [the English template](templates/recipe.md) and
[the Chinese template](templates/recipe.zh-CN.md) into a task directory. Explain
one user goal, its inputs, and a checkable output. Prefer a README and a runnable
script; use a notebook when intermediate analysis or charts improve the explanation.
Keep language-neutral request and response fixtures in the task directory and
mark synthetic data explicitly. Translate prose while sharing executable code.

Python is the primary implementation. Add Node.js for a common application use
case, cURL for basic calls, and Java for a concrete user need. Languages may share
test cases but must pass their own runtime checks. A language being listed does
not establish its live acceptance.

Python uses Ruff's Google docstring convention, import checks and required
annotations for `examples/` and `scripts/`; tests may omit those presentation
rules so their fixtures stay compact. Keep production example modules under
roughly 300 lines where practical. Split a module when credential policy,
transport, parsing or file export becomes an independent responsibility; test
files may be larger when their cases are genuinely orthogonal.

For integrations, state the exact product (for example Claude Code versus Claude
web, or Codex versus the OpenAI API), source URL, date checked, and client version
when actually tested. Link common MCP setup instead of copying its full contract.
Do not invent menu items, headers, authentication modes, or compatibility claims.

## Verification

New request logic needs observable tests for success, valid empty data, rejection,
unknown outcomes, and preservation of the original request identity. Check budgets,
redirect handling, credentials, and whether another HTTP call was made. Default
tests are offline; a pull request must not spend user Credits.

```sh
uv sync --frozen --group dev
uv run --frozen python -m pytest -q
uv run --frozen ruff check .
uv run --frozen ruff format --check examples tests scripts
npm test
uv run --frozen python scripts/check_docs.py
git diff --check
```

Check local Markdown links and shell syntax when changing guides. Record actual
commands, results, runtime versions, and skipped checks in the pull request.
Live acceptance additionally records the selected service/environment, date,
operation, caller version, and safe outcome. Never commit API keys, OAuth tokens,
cookies, real comments, or private connection details. Synthetic fixture files
remain tracked; generated local requests and responses stay ignored.

Acceptance receipts and pull request descriptions cover documented API behavior
and observable results. Keep internal routing, operational diagnostics and private
service arrangements outside this public repository.

## Continuous integration

[GitHub Actions](.github/workflows/ci.yml) runs on every pull request, including
documentation-only changes, and on pushes to main. Its stable check name is
`Cookbook CI`. It uses Python 3.12, Node.js 22 and the locked Python dependencies.
The job runs Python/Node.js tests, Ruff lint/format, tracked JSON parsing, local
Markdown link checks and `bash -n` for shell examples. It also rejects unexpected
changes to tracked files. Test and document checks need no API keys or live data
requests; dependency installation still downloads public packages.

The document checker parses examples without executing them. It checks inline
local link targets; remote URLs, heading fragments and reference-style links are
outside this check. Run actual API/client acceptance separately with an explicit
scope and budget. Keep `Cookbook CI` running for all PRs so a required merge check
cannot remain pending merely because only documentation changed.

## Verification labels

- **Offline tested**: the listed language's behavior tests passed against mocks.
- **Setup documented**: instructions have a linked source; no client success is implied.
- **Trial / pending**: the transport, authorization, or tool mount still needs acceptance.
- **Live verified**: provide the date, client/runtime version, service, and observed
  result; distinguish connection checks from successful paid data retrieval.

## Staged rollout / 逐步展开

1. **Current stage / 当前阶段**: three navigation layers; Python and Node.js search,
   detail and comments recipes; a local CSV exporter and bounded keyword-to-CSV
   workflow; [comments verified through page 3](docs/acceptance/xiaohongshu-comments-page3-2026-12-29.md)
   and an explicit [pagination guide](examples/xiaohongshu/pagination/);
   [single-page comments-to-insights](examples/xiaohongshu/comments_to_insights/)
   with local coverage preparation and cited synthetic reports; REST/MCP/CLI starts;
   six client guides with explicit verification states; [Douyin video search/detail](examples/douyin/)
   with Python/Node.js/cURL and a [keyword-to-video workflow](examples/douyin/keyword_to_video/)
   that exports snapshot CSV and cited content-analysis material locally;
   [Kuaishou](examples/kuaishou/) and [WeChat Channels](examples/wechat_channels/)
   content search/detail examples with exact-identity and reference checks.
2. **Next / 下一阶段**: extend beyond the [accepted single-page workflow](docs/acceptance/xiaohongshu-2026-12-28.md)
   only for a concrete task and approved budget. Test AI clients individually and
   record versions before marking their connections verified.
3. **As demand grows / 按需求扩展**: add task-driven commerce recipes, Java, and an
   automatically generated index when manual navigation becomes costly.

The current stage does not create empty future domains, a full SDK, a separate
website, or an automated index. Their maintenance cost needs actual content demand.

## Postman examples

The [Postman starter](postman/README.md) shares the existing API recipe fixtures.
Its Node.js tests run in Cookbook CI without sending HTTP requests or installing
Postman runtime dependencies. They check contract/default drift and execute the
embedded scripts with synthetic responses. Keep credentials blank in committed
environments, preserve original-key recovery and explicit per-request consent,
and test actual Postman Runtime behavior separately before claiming compatibility.
