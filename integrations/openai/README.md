# OpenAI: Codex, ChatGPT and API

[简体中文](README.zh-CN.md) · [Cookbook](../../README.md)

**Status: setup documented; cookbook end-to-end acceptance pending.** Sources checked
on 2026-12-28: [KlearData service setup](https://dashboard.kleardata.ai/agent-setup?format=markdown) · [OpenAI MCP documentation](https://developers.openai.com/codex/mcp). Source verification flags are not a live receipt from this
repository. No installed client version was tested here.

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
