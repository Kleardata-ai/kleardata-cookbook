# Claude

[English](README.md) · [Cookbook](../../README.zh-CN.md)

**状态：网页分析未测试；按当前范围暂缓登录和 MCP 验收。**
依据核对日期为 2026-12-28：
[KlearData service setup](https://dashboard.kleardata.ai/agent-setup?format=markdown) · [Claude Code MCP documentation](https://code.claude.com/docs/en/mcp)。来源页的验证标记不等于本仓库的实际回执；未实测原生客户端版本；本轮网页操作结果单独记录于下方回执。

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

本轮网页先显示安全验证，随后进入登录页，尚未提交分析任务或上传文件。
维护者已选择本轮不登录，因此暂停该网页路径；不能据此判断 Claude 的报告质量。
Claude Code、桌面版及 MCP 工具挂载也未在本轮实测。
