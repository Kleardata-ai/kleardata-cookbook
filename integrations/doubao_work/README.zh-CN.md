# Doubao Work / 豆包工作

[English](README.md) · [Cookbook](../../README.zh-CN.md)

**状态：已有接入说明，本仓库端到端验收待完成。** 依据核对日期为 2026-12-28：
[KlearData service setup](https://dashboard.kleardata.ai/agent-setup?format=markdown)。来源页的验证标记不等于本仓库的实际回执；本轮未操作已安装客户端或记录其版本。

## 本机自定义连接器试用路径

正式接入页将此路径标为**试用**：OAuth 成功、连接器启用仍不能证明原生聊天会话已挂载工具。
该路径的自定义连接器仅在本机使用。

1. 有相同 URL 的正常连接时复用；否则打开 **技能·连接器·伙伴 → 连接器 → 管理连接器 →
   新建 → 新建自定义连接器**。
2. 创建只含 URL 的 HTTP 连接器，名称 `kleardata`，地址 `https://api.kleardata.ai/mcp`，
   Headers 留空，不添加静态凭据。
3. 信任并按需完成原生 KlearData OAuth，然后新建会话让工具加载；文档中的 macOS 快捷键为 `⌘J`。
4. 执行共用连接检查。没有工具时刷新一次并记录实际阶段，不反复打开相同授权 URL。

浏览器授权、连接器启用或配置可解析都不等于验收通过。本阶段不安装传输桥，
也不宣称该连接器可用于云端或网页会话。

## 共用验证与后续任务

按 [MCP 快速开始](../../quickstarts/mcp.zh-CN.md)完成授权、`tools/list` 与
`connection_status` 检查。保留已有正常连接和无关配置，凭据由客户端原生授权管理，
不写聊天或仓库文件。

连接检查成功后，按原任务预算继续。需要可编程 HTTP 调用时可单独使用
[REST 配方](../../examples/xiaohongshu/note_comments/README.zh-CN.md)，
但它不能代替该客户端实际挂载 MCP 工具的验证。
