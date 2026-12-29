# KlearData Cookbook

[English](README.md) · [接口文档](https://docs.kleardata.ai/) · [控制台](https://dashboard.kleardata.ai/)

用 KlearData 完成具体数据任务的可运行配方。从一次有明确预算的调用开始，
保存完整结果，再继续处理或分析。

## 第一次使用

| 我想做什么 | 从这里开始 |
| --- | --- |
| 在程序中调用 API | [REST 快速开始](quickstarts/rest.zh-CN.md) |
| 连接 AI 助手 | [MCP 快速开始](quickstarts/mcp.zh-CN.md) |
| 在终端运行命令 | [CLI 快速开始](quickstarts/cli.zh-CN.md) |

## 按任务找示例

| 任务 | 语言 | 验证状态 |
| --- | --- | --- |
| [按关键词搜索笔记（v2）](examples/xiaohongshu/note_search/README.zh-CN.md) | Python、Node.js、cURL | [2026-12-28 真实验收通过](docs/acceptance/xiaohongshu-2026-12-28.md) |
| [读取一篇笔记详情（v2）](examples/xiaohongshu/note_detail/README.zh-CN.md) | Python、Node.js、cURL | [2026-12-28 真实验收通过](docs/acceptance/xiaohongshu-2026-12-28.md) |
| [获取小红书笔记评论（v1）](examples/xiaohongshu/note_comments/README.zh-CN.md) | Python、Node.js、cURL | [2026-12-29 首屏与第二页真实通过](docs/acceptance/xiaohongshu-comments-pagination-2026-12-29.md) |
| [读取评论回复（v1）](examples/xiaohongshu/comment_replies/README.zh-CN.md) | Python、Node.js、cURL | [离线通过，真实验收阻塞](docs/acceptance/xiaohongshu-pagination-replies-2026-12-28.md) |
| [分页与回复](examples/xiaohongshu/pagination_and_replies/README.zh-CN.md) | 显式分页步骤 | [搜索续页通过，评论/回复阻塞](docs/acceptance/xiaohongshu-pagination-replies-2026-12-28.md) |
| [已保存评论转 CSV](examples/xiaohongshu/comments_to_csv/README.zh-CN.md) | Python，无网络 | 离线通过 |
| [关键词→一篇笔记→评论→CSV](examples/xiaohongshu/keyword_to_comments/README.zh-CN.md) | 串联以上配方 | [真实流程通过，CSV 15 行](docs/acceptance/xiaohongshu-2026-12-28.md) |
| [已保存评论→用户需求与内容选题](examples/xiaohongshu/comments_to_insights/README.zh-CN.md) | Python 准备；中英文 AI 提示词 | [本地验收通过，合成参考报告](docs/acceptance/xiaohongshu-insights-2026-12-29.md) |

API 配方仍使用合成响应；[真实验收回执](docs/acceptance/xiaohongshu-2026-12-28.md)记录了指定版本的
成功调用、同键重放、保存结果读取与真实 CSV 导出。另见[评论两页验收](docs/acceptance/xiaohongshu-comments-pagination-2026-12-29.md)，
各回执仅代表对应日期的有界验证。

## 按工具找接入指南

| 工具 | 指南范围 | 本仓库验收状态 |
| --- | --- | --- |
| [Claude](integrations/claude/README.zh-CN.md) | Claude Code；Claude 应用远程连接器 | 网页分析与 MCP 暂缓 |
| [OpenAI](integrations/openai/README.zh-CN.md) | 区分 Codex、ChatGPT 和 API 接入 | 游客文本已实测；报告须审校 |
| [WorkBuddy](integrations/workbuddy/README.zh-CN.md) | 连接器 → 自定义连接器 | 端到端待实测 |
| [TRAE](integrations/trae/README.zh-CN.md) | 当前客户端的远程 MCP 要求 | 传输与鉴权待实测 |
| [千问办公](integrations/qwen_office/README.zh-CN.md) | 扩展 → 连接器 | 端到端待实测 |
| [豆包工作](integrations/doubao_work/README.zh-CN.md) | 本机自定义连接器试用路径 | 会话工具挂载待实测 |

这些页面提供接入步骤，不代表每个客户端、版本都已验证。每篇标明文档依据，
区分已核对步骤和实际连接结果。

## 配方如何组织

一篇配方完成一个任务，写清目标、前置条件、命令、预期结果、预算、分页恢复和验证状态。
同一任务的不同语言版本放在一起，共用请求与响应样例。Python 为主；高频基础调用补充
Node.js；Java 按明确需求增加。cURL 保留在配方说明中。

参数、价格与鉴权契约继续由正式文档维护。示例不自动重试、翻页或切换服务；
结果未知时保留原幂等键。凭据和实际响应只保存在本地，入库样例只含合成数据。

## 开发与贡献

Python 检查需要 Python 3.12+ 和 [uv](https://docs.astral.sh/uv/)。
JavaScript 检查需要 Node.js 22+，无需安装 npm 依赖。

```sh
uv sync --frozen --group dev
uv run --frozen python -m pytest -q
uv run --frozen ruff check .
npm test
```

测试模拟 HTTP，不执行 API 采购。架构、配方模板、语言策略和后续阶段见
[贡献指南](CONTRIBUTING.md)。

## 许可证

[MIT](LICENSE)。
