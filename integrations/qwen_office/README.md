# Qwen Work / 千问办公

[简体中文](README.zh-CN.md) · [Cookbook](../../README.md)

**Status: setup documented; cookbook end-to-end acceptance pending.** Sources checked
on 2026-12-28: [KlearData service setup](https://dashboard.kleardata.ai/agent-setup?format=markdown). Source verification flags are not a live receipt from this
repository. No installed client version was tested here.

## Connect from Qwen Work

1. Open **Extensions → Connectors → Add** in Qwen Work. Reuse a working same-URL
   connector when one exists.
2. For a new connection, choose **Streamable HTTP**, name it `kleardata`, and use
   `https://api.kleardata.ai/mcp`. Leave Headers empty; do not add a static API key
   to this OAuth setup.
3. Trust and enable the connector. Complete the official KlearData browser OAuth
   flow if requested.
4. Start a **new task** so tools load. If tools remain absent, reload once without
   repeating OAuth, then perform the shared connection check.

This guide targets **Qwen Work (千问办公)**. It is not a Qwen model API recipe or
an assertion that every Qwen chat product exposes the same connectors.

## Shared verification and next task

Use the [MCP quickstart](../../quickstarts/mcp.md) for the common authorization,
`tools/list`, and `connection_status` checks. Preserve existing working connections
and unrelated configuration. Use native client authorization rather than putting
credentials in a chat or repository file.

After a successful connection check, continue your original task within its budget.
For a programmable HTTP client, use the [REST recipe](../../examples/xiaohongshu/note_comments/)
separately; it is not a replacement for checking that this client mounted MCP tools.
