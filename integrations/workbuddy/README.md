# WorkBuddy

[简体中文](README.zh-CN.md) · [Cookbook](../../README.md)

**Status: setup documented; cookbook end-to-end acceptance pending.** Sources checked
on 2026-12-28: [KlearData service setup](https://dashboard.kleardata.ai/agent-setup?format=markdown). Source verification flags are not a live receipt from this
repository. No installed client version was tested here.

## Add a custom connector

1. Open **Connectors → Custom Connector**. Inspect existing entries and reuse a
   working one for the exact KlearData URL.
2. If a new connection is needed, add a URL-only **Streamable HTTP** connector
   named `kleardata` with `https://api.kleardata.ai/mcp`. Leave Headers empty.
3. Find the connector, choose **Trust**, and keep it enabled. Complete KlearData's
   official browser registration/login and OAuth authorization when required.
4. Reload or open one new task so tools load, then perform the shared connection check.

These steps describe **WorkBuddy Connectors**, not a guessed CodeBuddy IDE JSON
configuration. Record the WorkBuddy version and actual menu labels in a live receipt.

## Shared verification and next task

Use the [MCP quickstart](../../quickstarts/mcp.md) for the common authorization,
`tools/list`, and `connection_status` checks. Preserve existing working connections
and unrelated configuration. Use native client authorization rather than putting
credentials in a chat or repository file.

After a successful connection check, continue your original task within its budget.
For a programmable HTTP client, use the [REST recipe](../../examples/xiaohongshu/note_comments/)
separately; it is not a replacement for checking that this client mounted MCP tools.
