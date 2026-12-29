# Claude

[简体中文](README.zh-CN.md) · [Cookbook](../../README.md)

**Status: web analysis untested; sign-in and MCP acceptance deferred for this scope.**
Sources checked
on 2026-12-28: [KlearData service setup](https://dashboard.kleardata.ai/agent-setup?format=markdown) · [Claude Code MCP documentation](https://code.claude.com/docs/en/mcp). Source verification flags are not a live receipt from this
repository. No native client version was tested here. The dated web receipt below records this run separately.

## Claude Code

The service setup page documents native Claude Code MCP configuration. Reuse a
working same-URL entry. Only when no working entry exists, add the remote server:

```sh
claude mcp add --transport http kleardata https://api.kleardata.ai/mcp
```

Open `/mcp`, trust the server if prompted, and complete the native KlearData OAuth
flow when required. Load the tools and run the shared connection check below.
Do not repeat authorization for a connection that already works.

## Claude web and desktop

Use the product's [remote connector flow](https://support.claude.com/en/articles/11175166-get-started-with-custom-connectors-using-remote-mcp)
if available to your account. Add the KlearData remote URL through that interface;
a Claude Code command does not configure the web app. Record the actual product,
plan/workspace access, and client version when accepting this path.

## Shared verification and next task

Use the [MCP quickstart](../../quickstarts/mcp.md) for the common authorization,
`tools/list`, and `connection_status` checks. Preserve existing working connections
and unrelated configuration. Use native client authorization rather than putting
credentials in a chat or repository file.

After a successful connection check, continue your original task within its budget.
For a programmable HTTP client, use the [REST recipe](../../examples/xiaohongshu/note_comments/)
separately; it is not a replacement for checking that this client mounted MCP tools.

## Actual use: a report from one saved comments page

Run date: 2026-12-29. Use the same synthetic input and Chinese prompt from
[comments to insights](../../examples/xiaohongshu/comments_to_insights/). See the
[observed receipt](../../docs/acceptance/claude-chatgpt-2026-12-29.md).

1. Prepare `analysis-input.json` locally as the recipe describes, then start a new
   conversation. Share only synthetic or reviewed/redacted text.
2. Upload that JSON when the account supports it, or paste its full contents. Add
   the recipe's Chinese prompt; do not supply the reference report as an answer.
   Record file upload and text paste separately. One does not qualify the other.
3. Check every ID, included/excluded group, quote and single-page limitation. This
   fixture has 12 unique IDs, 10 with text, 9 substantive comments, 1 link request
   and 2 missing bodies.
4. Reconcile the introduction, group table, denominators and conclusion. Empty
   bodies must not acquire invented quotation footnotes. Themes may overlap; the
   included/excluded record ledger must reconcile without double-counting.

If needed, request a correction and inspect the entire new answer again:

> Using only the original JSON, enumerate every comment_id and assign each to
> exactly one included/excluded group. The comments list is already deduplicated;
> duplicate_rows counts removed rows, so do not subtract it again. Reconcile all
> groups to unique_comments, verify quotes verbatim, and create no quotations for
> empty bodies. Correct the introduction, tables and conclusion consistently.
> List theme ID sets/counts without proportions. Do not fetch additional data.

The web page initially showed security verification and then reached sign-in. No
analysis task or file was submitted. The maintainer deferred sign-in, so this path
was paused; this observation says nothing about Claude report quality. Claude
Code, desktop and MCP tool mounting were not exercised in this run.
