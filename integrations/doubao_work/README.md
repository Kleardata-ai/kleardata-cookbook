# Doubao Work / 豆包工作

[简体中文](README.zh-CN.md) · [Cookbook](../../README.md)

**Status: setup documented; cookbook end-to-end acceptance pending.** Sources checked
on 2026-12-28: [KlearData service setup](https://dashboard.kleardata.ai/agent-setup?format=markdown). Source verification flags are not a live receipt from this
repository. No installed client version was tested here.

## Local custom connector trial

The service setup page identifies this as a **trial**: successful OAuth and an
enabled connector do not yet prove that a native chat session mounted the tools.
Custom connectors in this flow are local-computer only.

1. Reuse a working same-URL entry if available. Otherwise open **Skills · Connectors ·
   Partners → Connectors → Manage Connectors → New → New Custom Connector**.
2. Create a URL-only HTTP connector named `kleardata` for
   `https://api.kleardata.ai/mcp`. Leave Headers empty and add no static credentials.
3. Trust it and complete native KlearData OAuth if needed. Start a new session
   (`⌘J` in the documented macOS flow) so tools can load.
4. Perform the shared connection check. If tools are missing, reload once and report
   the observed stage; do not repeatedly open the same authorization URL.

Browser authorization, connector enablement, and configuration parsing are not
connection acceptance. This stage does not install a transport bridge or claim
that the connector works in a cloud/web session.

## Shared verification and next task

Use the [MCP quickstart](../../quickstarts/mcp.md) for the common authorization,
`tools/list`, and `connection_status` checks. Preserve existing working connections
and unrelated configuration. Use native client authorization rather than putting
credentials in a chat or repository file.

After a successful connection check, continue your original task within its budget.
For a programmable HTTP client, use the [REST recipe](../../examples/xiaohongshu/note_comments/)
separately; it is not a replacement for checking that this client mounted MCP tools.
