# WorkBuddy

[English](README.md) · [Cookbook](../../README.zh-CN.md)

**状态：已有接入说明，本仓库端到端验收待完成。** 依据核对日期为 2026-12-28：
[KlearData service setup](https://dashboard.kleardata.ai/agent-setup?format=markdown)。来源页的验证标记不等于本仓库的实际回执；本轮未操作已安装客户端或记录其版本。

## 添加自定义连接器

1. 打开 **连接器 → 自定义连接器**，已有相同 KlearData URL 的正常连接时复用。
2. 需要新建时，使用只含 URL 的 **Streamable HTTP** 连接器，名称 `kleardata`，
   地址 `https://api.kleardata.ai/mcp`，Headers 留空。
3. 找到该连接器，点击 **信任** 并保持启用；需要时在官方浏览器完成 KlearData 注册、登录与 OAuth 授权。
4. 刷新或新建一次任务，让工具加载，再执行共用连接检查。

这些步骤针对 **WorkBuddy 连接器**，不套用猜测的 CodeBuddy IDE JSON 配置。
真实验收需记录 WorkBuddy 版本与实际菜单名称。

## 共用验证与后续任务

按 [MCP 快速开始](../../quickstarts/mcp.zh-CN.md)完成授权、`tools/list` 与
`connection_status` 检查。保留已有正常连接和无关配置，凭据由客户端原生授权管理，
不写聊天或仓库文件。

连接检查成功后，按原任务预算继续。需要可编程 HTTP 调用时可单独使用
[REST 配方](../../examples/xiaohongshu/note_comments/README.zh-CN.md)，
但它不能代替该客户端实际挂载 MCP 工具的验证。
