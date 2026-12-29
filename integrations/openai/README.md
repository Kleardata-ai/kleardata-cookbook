# OpenAI: Codex, ChatGPT and API

[简体中文](README.zh-CN.md) · [Cookbook](../../README.md)

**Status: ChatGPT web exercised; report-quality checks failed; MCP end-to-end pending.**
Sources checked
on 2026-12-28: [KlearData service setup](https://dashboard.kleardata.ai/agent-setup?format=markdown) · [OpenAI MCP documentation](https://developers.openai.com/codex/mcp). Source verification flags are not a live receipt from this
repository. No native client version was tested here. The dated web receipt below records this run separately.

## Codex

For a new personal native MCP entry, the KlearData setup page documents:

```sh
codex mcp add kleardata --url https://api.kleardata.ai/mcp
```

Reuse an existing working same-URL entry instead. The add command may complete
OAuth itself; do not run a second login. Only if the entry still needs authentication,
use `codex mcp login` with that entry's actual alias. Let the native client handle
its browser and callback, then load tools and verify the connection.

## ChatGPT

ChatGPT has its own Apps/plugins/custom MCP setup, depending on the current product
and workspace. Local Codex configuration does not configure ChatGPT web. Follow
[OpenAI's current MCP guidance](https://developers.openai.com/codex/mcp) and the
KlearData setup page for the available native path. The service setup page marks
the ChatGPT trial as not verified; this guide does not claim host publication or
successful tool mounting.

## OpenAI API

An application using the [OpenAI API's remote MCP tools](https://developers.openai.com/api/docs/guides/tools-connectors-mcp)
is a separate integration. Its OpenAI credential and KlearData authorization have
different owners. This stage does not provide an API agent implementation or reuse
interactive Codex login state as an application credential.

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

This run pasted text into the signed-out ChatGPT website; no exact model/build
was displayed. The first answer omitted c05 from its ledger, reported 8 substantive
comments, and invented quote text for two empty bodies. A follow-up repaired the
9+1+2=12 ledger and produced 10 matching nonempty quotes, but its introduction
still said 9 nonempty/8 substantive comments. Report quality therefore remains
failed. File upload, signed-in access and MCP connection are unverified.
