# OpenAI: Codex, ChatGPT and API

[English](README.md) · [Cookbook](../../README.zh-CN.md)

**状态：ChatGPT 游客文本已实测；报告须人工审校；登录、上传和 MCP 暂缓。**
依据核对日期为 2026-12-28：
[KlearData service setup](https://dashboard.kleardata.ai/agent-setup?format=markdown) · [OpenAI MCP documentation](https://developers.openai.com/codex/mcp)。来源页的验证标记不等于本仓库的实际回执；未实测原生客户端版本；本轮网页操作结果单独记录于下方回执。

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

## 单页评论报告的实际使用验收

验收日期：2026-12-29；使用[单页评论洞察配方](../../examples/xiaohongshu/comments_to_insights/README.zh-CN.md)
的同一合成输入与中文提示词。详见[实际验收回执](../../docs/acceptance/claude-chatgpt-2026-12-29.md)。

1. 按配方生成本地 `analysis-input.json`，在客户端新建对话。只分享合成数据或已审查的脱敏正文。
2. 账户支持上传时选择该 JSON；不支持时可粘贴 JSON 全文。再粘贴配方中的中文提示词，
   不把参考报告作为答案一并提交。上传文件与粘贴文本应分别记录，不能相互替代验收。
3. 核对报告中的全部 ID、采用与排除去向、正文引语及单页边界；
   本合成输入应得到 12 个独立 ID、10 条有正文、9 条实质内容、1 条求链接、2 条缺正文。
4. 检查报告的开头、分组表、主题分母和最终结论是否一致。正文为空的记录只能说明不可用，
   不能把模型补写的说明放进“原话”脚注。主题可交叉，采用/排除的总账应互斥。

发现问题时可追加以下核对请求；追加后仍须重新核对，不能自动视为通过：

> 只基于原 JSON，逐一列出全部 comment_id，为每个 ID 指定一个采用或排除去向。
> comments 列表已去重，duplicate_rows 是已移除的重复行，不要再次扣减。
> 验证分组总和等于 unique_comments，逐字核对引语，空正文不要生成原话脚注。
> 开头、表格和结论都要同步纠正；只列主题 ID 集合与计数，不输出比例，不联网追加数据。

本轮只使用未登录网页的文本入口，页面未显示确切模型或版本。旧提示词的两份失败报告
保留在回执中；修订后的最终中文提示词已在三个新对话验证正常页、空数据和纯指令评论。
正常页的 12 个 ID、9 条采用/3 条排除和 10 条原话通过核对，边界输入未产生无依据产品选题。
但正常输出仍缺少正文脚注标记，并给 c09 推断了原文未说明的出行场景，分享前必须修正。
不能将这些基础检查写成整份报告自动验收通过。登录、文件上传、Claude 与 MCP 按维护者范围暂缓。

无需登录时直接粘贴提示词和 JSON 即可；边界样例见[游客文本验收](../../examples/xiaohongshu/comments_to_insights/README.zh-CN.md#不登录也可执行的文本验收)。
