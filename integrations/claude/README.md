# Claude

[简体中文](README.zh-CN.md) · [Cookbook](../../README.md)

**Status: setup documented; cookbook end-to-end acceptance pending.** Sources checked
on 2026-12-28: [KlearData service setup](https://dashboard.kleardata.ai/agent-setup?format=markdown) · [Claude Code MCP documentation](https://code.claude.com/docs/en/mcp). Source verification flags are not a live receipt from this
repository. No installed client version was tested here.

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
