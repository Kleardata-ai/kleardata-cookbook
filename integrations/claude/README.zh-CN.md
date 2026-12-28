# Claude

[English](README.md) · [Cookbook](../../README.zh-CN.md)

**状态：已有接入说明，本仓库端到端验收待完成。** 依据核对日期为 2026-12-28：
[KlearData service setup](https://dashboard.kleardata.ai/agent-setup?format=markdown) · [Claude Code MCP documentation](https://code.claude.com/docs/en/mcp)。来源页的验证标记不等于本仓库的实际回执；本轮未操作已安装客户端或记录其版本。

## Claude Code

正式接入页提供 Claude Code 原生 MCP 配置。沿用已有的同 URL 正常连接；
仅在没有正常连接时添加：

```sh
claude mcp add --transport http kleardata https://api.kleardata.ai/mcp
```

打开 `/mcp`，按提示信任服务，需要时完成 KlearData 原生 OAuth，再加载工具并执行下方连接检查。
已有正常连接时不重复授权。

## Claude 网页版与桌面版

账户具备对应功能时，使用产品自己的[远程连接器流程](https://support.claude.com/en/articles/11175166-get-started-with-custom-connectors-using-remote-mcp)，
在该入口添加 KlearData 远程地址。Claude Code 命令不会配置网页应用；
验收时记录实际产品、套餐/工作区访问情况与客户端版本。

## 共用验证与后续任务

按 [MCP 快速开始](../../quickstarts/mcp.zh-CN.md)完成授权、`tools/list` 与
`connection_status` 检查。保留已有正常连接和无关配置，凭据由客户端原生授权管理，
不写聊天或仓库文件。

连接检查成功后，按原任务预算继续。需要可编程 HTTP 调用时可单独使用
[REST 配方](../../examples/xiaohongshu/note_comments/README.zh-CN.md)，
但它不能代替该客户端实际挂载 MCP 工具的验证。
