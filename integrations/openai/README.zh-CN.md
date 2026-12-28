# OpenAI: Codex, ChatGPT and API

[English](README.md) · [Cookbook](../../README.zh-CN.md)

**状态：已有接入说明，本仓库端到端验收待完成。** 依据核对日期为 2026-12-28：
[KlearData service setup](https://dashboard.kleardata.ai/agent-setup?format=markdown) · [OpenAI MCP documentation](https://developers.openai.com/codex/mcp)。来源页的验证标记不等于本仓库的实际回执；本轮未操作已安装客户端或记录其版本。

## Codex

新建个人原生 MCP 连接时，KlearData 接入页提供以下命令：

```sh
codex mcp add kleardata --url https://api.kleardata.ai/mcp
```

已有相同 URL 的正常连接时直接复用。添加命令可能已自动完成 OAuth，不再重复登录；
只有连接仍需鉴权时才使用 `codex mcp login`，指定实际连接名称。
由原生客户端处理浏览器和回调，再加载工具并验证连接。

## ChatGPT

ChatGPT 的 Apps、插件或自定义 MCP 入口随产品和工作区变化，本地 Codex 配置不会配置网页端。
按 [OpenAI 当前 MCP 指南](https://developers.openai.com/codex/mcp)与 KlearData 接入页选择实际可用路径。
服务接入页把 ChatGPT 标为未验证的试用路径；本指南不宣称已完成宿主发布或会话工具挂载。

## OpenAI API

通过 [OpenAI API 的远程 MCP 工具](https://developers.openai.com/api/docs/guides/tools-connectors-mcp)
构建应用属于另一种接入，OpenAI 凭据与 KlearData 授权各自独立。
本阶段不增加 API Agent 实现，也不把交互式 Codex 登录状态当作应用凭据。

## 共用验证与后续任务

按 [MCP 快速开始](../../quickstarts/mcp.zh-CN.md)完成授权、`tools/list` 与
`connection_status` 检查。保留已有正常连接和无关配置，凭据由客户端原生授权管理，
不写聊天或仓库文件。

连接检查成功后，按原任务预算继续。需要可编程 HTTP 调用时可单独使用
[REST 配方](../../examples/xiaohongshu/note_comments/README.zh-CN.md)，
但它不能代替该客户端实际挂载 MCP 工具的验证。
