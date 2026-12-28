# Qwen Work / 千问办公

[English](README.md) · [Cookbook](../../README.zh-CN.md)

**状态：已有接入说明，本仓库端到端验收待完成。** 依据核对日期为 2026-12-28：
[KlearData service setup](https://dashboard.kleardata.ai/agent-setup?format=markdown)。来源页的验证标记不等于本仓库的实际回执；本轮未操作已安装客户端或记录其版本。

## 从千问办公连接

1. 在千问办公打开 **扩展 → 连接器 → 添加**，已有同 URL 的正常连接时复用。
2. 新建时选择 **Streamable HTTP**，名称 `kleardata`，
   URL 为 `https://api.kleardata.ai/mcp`，Headers 留空；此 OAuth 路径不添加静态 API Key。
3. 信任并启用连接器，需要时在官方浏览器完成 KlearData OAuth 授权。
4. **新建任务**让工具加载；若工具仍缺失，刷新一次而非重复 OAuth，再执行共用连接检查。

本指南针对 **千问办公（Qwen Work）**，不是通义千问模型 API 示例，
也不表示所有千问聊天产品都有相同连接器入口。

## 共用验证与后续任务

按 [MCP 快速开始](../../quickstarts/mcp.zh-CN.md)完成授权、`tools/list` 与
`connection_status` 检查。保留已有正常连接和无关配置，凭据由客户端原生授权管理，
不写聊天或仓库文件。

连接检查成功后，按原任务预算继续。需要可编程 HTTP 调用时可单独使用
[REST 配方](../../examples/xiaohongshu/note_comments/README.zh-CN.md)，
但它不能代替该客户端实际挂载 MCP 工具的验证。
