# TRAE

[English](README.md) · [Cookbook](../../README.zh-CN.md)

**状态：已有接入说明，本仓库端到端验收待完成。** 依据核对日期为 2026-12-28：
[KlearData service setup](https://dashboard.kleardata.ai/agent-setup?format=markdown) · [TRAE MCP overview](https://docs.trae.ai/ide/model-context-protocol)。来源页的验证标记不等于本仓库的实际回执；本轮未操作已安装客户端或记录其版本。

## 核对当前客户端的 MCP 接入方式

从 [TRAE 官方 MCP 概览](https://docs.trae.ai/ide/model-context-protocol)进入当前产品文档。
本轮核对的 KlearData 接入页没有 TRAE 专项验收回执，因此此页是兼容性核对步骤，
不宣称已完成逐菜单接入。

1. 记录安装的 TRAE 产品与版本，打开该版本文档中的 MCP 设置。
2. 确认支持远程 **Streamable HTTP** 与服务要求的原生 OAuth；仅支持本地 stdio 或 SSE 不等于兼容。
3. 两者具备时，复用同 URL 连接，或按该版本字段添加 KlearData URL 并完成原生授权。
4. 加载工具后执行共用连接检查；鉴权或会话挂载不支持时，记录实际失败阶段。

不把其他客户端 JSON 当作 TRAE 配置。本阶段不新增适配器、传输桥，也不自动切换为 REST/CLI。

## 共用验证与后续任务

按 [MCP 快速开始](../../quickstarts/mcp.zh-CN.md)完成授权、`tools/list` 与
`connection_status` 检查。保留已有正常连接和无关配置，凭据由客户端原生授权管理，
不写聊天或仓库文件。

连接检查成功后，按原任务预算继续。需要可编程 HTTP 调用时可单独使用
[REST 配方](../../examples/xiaohongshu/note_comments/README.zh-CN.md)，
但它不能代替该客户端实际挂载 MCP 工具的验证。
