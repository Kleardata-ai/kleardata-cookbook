# MCP quickstart

[简体中文](mcp.zh-CN.md) · [Cookbook](../README.md)

Connect your assistant to **KlearData production** using its native remote MCP
support. Setup facts below were checked against the public service guide on
2026-12-28; this cookbook has not performed client end-to-end acceptance.

## Select the native client

| Setting | Value |
| --- | --- |
| New server name | `kleardata` |
| Remote URL | `https://api.kleardata.ai/mcp` |
| Transport | Streamable HTTP |
| New personal connection | Native OAuth flow |

Reuse an existing working connection for that exact URL under its current alias.
For a new personal connection, follow the [current KlearData setup page](https://dashboard.kleardata.ai/agent-setup?format=markdown).
The setup page owns service URLs and authentication instructions.

Choose your client-specific guide:

- [Claude](../integrations/claude/)
- [OpenAI: Codex, ChatGPT and API](../integrations/openai/)
- [WorkBuddy](../integrations/workbuddy/)
- [TRAE](../integrations/trae/)
- [Qwen Work / 千问办公](../integrations/qwen_office/)
- [Doubao Work / 豆包工作](../integrations/doubao_work/)

## Verify without buying data

Complete native authorization, load the tools in a new session or reload once,
and ask the assistant to call `connection_status` through this connection.
Successful setup requires `status=connected`, `authenticated=true`,
`usage_recorded=false`, the expected `server_name`, and exact `mcp_url`.
A browser authorization screen alone does not prove the tools are mounted.

If a stage fails, preserve the observed error and fix that stage; do not repeat
OAuth or submit a paid task just to test connectivity. Keep credentials in the
client's own authorization/secret fields, never in a chat or committed config.

After verification, continue the original task within its scope and budget.
See [execution](https://docs.kleardata.ai/agent/querying) and
[task recovery](https://docs.kleardata.ai/agent/recovery).
