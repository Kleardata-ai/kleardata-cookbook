# TRAE

[简体中文](README.zh-CN.md) · [Cookbook](../../README.md)

**Status: setup documented; cookbook end-to-end acceptance pending.** Sources checked
on 2026-12-28: [KlearData service setup](https://dashboard.kleardata.ai/agent-setup?format=markdown) · [TRAE MCP overview](https://docs.trae.ai/ide/model-context-protocol). Source verification flags are not a live receipt from this
repository. No installed client version was tested here.

## Confirm the installed client's MCP path

The [official MCP overview](https://docs.trae.ai/ide/model-context-protocol) is the
entry for the installed TRAE product. The checked KlearData setup page has no
TRAE-specific acceptance receipt, so this is a compatibility checklist rather
than a verified click-by-click integration.

1. Record the installed TRAE product/version and open its documented MCP settings.
2. Confirm that this version supports remote **Streamable HTTP** and the service's
   native OAuth flow. Local stdio or SSE support alone does not establish compatibility.
3. If both are supported, reuse a same-URL entry or add the KlearData URL using that
   version's documented fields, then authorize through the native client.
4. Load the tools and perform the shared connection check. Report the actual failing
   stage if authorization or tool mounting is unsupported.

Do not paste another client's JSON config as if TRAE had the same schema. This
stage adds no adapter, transport bridge, or automatic switch to REST/CLI.

## Shared verification and next task

Use the [MCP quickstart](../../quickstarts/mcp.md) for the common authorization,
`tools/list`, and `connection_status` checks. Preserve existing working connections
and unrelated configuration. Use native client authorization rather than putting
credentials in a chat or repository file.

After a successful connection check, continue your original task within its budget.
For a programmable HTTP client, use the [REST recipe](../../examples/xiaohongshu/note_comments/)
separately; it is not a replacement for checking that this client mounted MCP tools.
