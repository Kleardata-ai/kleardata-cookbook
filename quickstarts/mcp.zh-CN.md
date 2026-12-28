# MCP 快速开始

[English](mcp.md) · [Cookbook](../README.zh-CN.md)

用客户端原生远程 MCP 功能连接 **KlearData 生产**。以下配置依据已于
2026-12-28 核对公开接入页；本仓库尚未执行客户端端到端验收。

## 选择客户端并连接

| 配置 | 内容 |
| --- | --- |
| 新连接名称 | `kleardata` |
| 远程地址 | `https://api.kleardata.ai/mcp` |
| 传输 | Streamable HTTP |
| 新个人连接鉴权 | 客户端原生 OAuth |

已有相同 URL 的正常连接时沿用原名称。新个人连接按
[KlearData 当前接入页](https://dashboard.kleardata.ai/agent-setup?format=markdown)操作，
服务地址与鉴权以该页为准。

按实际客户端选择指南：

- [Claude](../integrations/claude/README.zh-CN.md)
- [OpenAI：Codex、ChatGPT 与 API](../integrations/openai/README.zh-CN.md)
- [WorkBuddy](../integrations/workbuddy/README.zh-CN.md)
- [TRAE](../integrations/trae/README.zh-CN.md)
- [千问办公](../integrations/qwen_office/README.zh-CN.md)
- [豆包工作](../integrations/doubao_work/README.zh-CN.md)

## 不采购数据地验证连接

完成客户端原生授权，新建会话或刷新一次以加载工具，再让助手沿该连接实际调用
`connection_status`。成功需返回 `status=connected`、`authenticated=true`、
`usage_recorded=false`，且 `server_name` 与 `mcp_url` 符合当前连接。
浏览器授权成功不等于会话已经挂载工具。

失败时保留实际错误并处理对应阶段，不反复 OAuth，也不发起付费任务验证连通性。
凭据只进入客户端自己的授权或秘密字段，不写聊天或仓库配置。

连接通过后，按原任务范围与预算继续。执行和恢复见
[MCP 执行指南](https://docs.kleardata.ai/agent/querying)与
[任务恢复](https://docs.kleardata.ai/agent/recovery)。
