<p align="center">
  <a href="https://kleardata.ai/"><img src="assets/kleardata-icon.svg" alt="KlearData" width="72" height="72"></a>
</p>

<h1 align="center">KlearData Cookbook</h1>

<p align="center"><strong>面向应用和 AI Agent 的平台数据。</strong></p>

<p align="center">
  <a href="https://github.com/Kleardata-ai/kleardata-cookbook/actions/workflows/ci.yml"><img src="https://github.com/Kleardata-ai/kleardata-cookbook/actions/workflows/ci.yml/badge.svg?branch=main" alt="Cookbook CI"></a>
  <a href="CONTRIBUTING.md"><img src="https://img.shields.io/badge/Python-3.12%2B-3776AB?logo=python&logoColor=white" alt="Python 3.12 or newer"></a>
  <a href="CONTRIBUTING.md"><img src="https://img.shields.io/badge/Node.js-22%2B-5FA04E?logo=nodedotjs&logoColor=white" alt="Node.js 22 or newer"></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/License-MIT-16212A" alt="MIT License"></a>
</p>

<p align="center">
  <a href="README.md">English</a> ·
  <a href="https://kleardata.ai/zh">官网</a> ·
  <a href="https://docs.kleardata.ai/zh/api">API 文档</a> ·
  <a href="https://docs.kleardata.ai/zh/agent">Agent 指南</a> ·
  <a href="https://dashboard.kleardata.ai/">控制台</a> ·
  <a href="postman/README.zh-CN.md">Postman</a>
</p>

[KlearData](https://kleardata.ai/zh) 为应用、Agent 与研究团队提供可查询、可验证的平台数据。
可以通过 API 接入应用、报表与自动化工作流，通过 MCP 连接自己的 Agent，或在终端使用 CLI。

本 Cookbook 将这些接入方式整理为预算有界、可以运行的示例。目前配方覆盖
**小红书、抖音、快手和视频号**，提供 Python、Node.js 与 cURL 用法，以及
API Key / OAuth 鉴权、Postman 请求、CSV 导出与分析材料准备。
产品更广泛的电商、社媒及公开网页覆盖见[官网数据目录](https://kleardata.ai/data)。

![抖音离线示例输出预览（合成数据）：3 个独立作品、4 行搜索及详情快照，展示 videos.csv、Python 运行摘要与 analysis-input.json 节选。](assets/screenshots/douyin-offline-demo.zh-CN.png)

使用合成文件实际运行[离线示例](quickstarts/offline.zh-CN.md)后的输出预览：
**3 个独立作品、4 行快照**，生成 CSV 与分析材料；未调用 API，不消耗 Credits。
运行下方命令即可复现文件。[查看原图](assets/screenshots/douyin-offline-demo.zh-CN.png)。

## 5 分钟试跑，无需 API Key

下载完整仓库，在仓库根目录使用 **Python 3.12+** 和 macOS/Linux 终端运行。
本地演示仅用标准库和合成数据，无需账户、安装依赖或联网取数，不消耗 Credits。

```sh
DEMO_DIR="$(mktemp -d)"
python3 -m examples.douyin.keyword_to_video.python.main \
  --search examples/douyin/keyword_to_video/search.example.json \
  --detail examples/douyin/keyword_to_video/detail.example.json \
  --keyword '扫地机器人' --output "$DEMO_DIR/results"
printf '%s\n' "$DEMO_DIR/results"
```

打印的目录中有 videos.csv（**4 行快照、3 个独立作品**）和 analysis-input.json。
选中详情是同一作品的另一份快照。每次试跑使用新的临时目录，详见
[无 Key 快速开始](quickstarts/offline.zh-CN.md)的环境准备、预期覆盖和后续步骤。

## 先选一个场景

| 我想完成什么 | 推荐配方 | 得到什么 |
| --- | --- | --- |
| 准备短视频内容研究 | [抖音关键词→作品→详情](examples/douyin/keyword_to_video/README.zh-CN.md) | 作品快照 CSV 与可引用的分析材料 |
| 从评论中整理消费者需求 | [已保存评论→洞察](examples/xiaohongshu/comments_to_insights/README.zh-CN.md) | 双语 CSV/JSON、证据报告和结果图 |
| 不写代码浏览四平台请求 | [Postman 入门包](postman/README.zh-CN.md) | 10 个请求、合成 Examples 与空白环境 |

各配方均标明验收范围。离线演示使用合成数据；真实 API 调用需要凭证，并单独核对 Credits 预算。

## 第一次使用

| 我想做什么 | 从这里开始 |
| --- | --- |
| 在程序中调用 API | [REST 快速开始](quickstarts/rest.zh-CN.md) |
| 导入请求并在 Postman 调试 | [公共工作区](https://www.postman.com/tqt-123-s-team/workspace/kleardata-api-cookbook) · [配置指南](postman/README.zh-CN.md) |
| 连接 AI 助手 | [MCP 快速开始](quickstarts/mcp.zh-CN.md) |
| 在终端运行命令 | [CLI 快速开始](quickstarts/cli.zh-CN.md) |

![Postman 中文导读版：保留未登录公共页面的真实英文界面，标明四平台 10 个请求、合成 Example 和未选择环境的状态。](assets/screenshots/postman-starter.zh-CN.png)

通过 [Postman 入门包](postman/README.zh-CN.md)免写代码浏览请求。中文导读保留真实英文界面，
说明四平台目录与已保存的合成 Example；画面中的状态和 Credits 均为样例值，未发送 API 请求。
[放大导读图](assets/screenshots/postman-starter.zh-CN.png) · [英文原图](assets/screenshots/postman-starter.png)。

## 选择鉴权方式

| 方式 | 适用场景 | 凭证设置 |
| --- | --- | --- |
| API Key | 自己控制的服务端、脚本或 CI | 在控制台创建 Key，无需刷新令牌 |
| OAuth | 需要用户授权的应用、个人授权连接 | 首次浏览器登录并同意授权，之后刷新到期令牌 |

两者调用同一套业务接口，均受账户权限及相应额度限制并消耗 Credits。凭证应保密。
用量查询、刷新和撤销的完整区别及代码见
[API Key / OAuth 对比与 Python / Node.js 示例](quickstarts/oauth.zh-CN.md)。

## 按任务找示例

| 任务 | 语言 | 验证状态 |
| --- | --- | --- |
| [按关键词搜索笔记（v2）](examples/xiaohongshu/note_search/README.zh-CN.md) | Python、Node.js、cURL | [2026-12-28 真实验收通过](docs/acceptance/xiaohongshu-2026-12-28.md) |
| [读取一篇笔记详情（v2）](examples/xiaohongshu/note_detail/README.zh-CN.md) | Python、Node.js、cURL | [2026-12-28 真实验收通过](docs/acceptance/xiaohongshu-2026-12-28.md) |
| [获取小红书笔记评论（v1）](examples/xiaohongshu/note_comments/README.zh-CN.md) | Python、Node.js、cURL | [2026-12-29 已真实验收到第三页](docs/acceptance/xiaohongshu-comments-page3-2026-12-29.md) |
| [有界分页](examples/xiaohongshu/pagination/README.zh-CN.md) | Python / Node.js 显式分页步骤 | [评论第三页通过](docs/acceptance/xiaohongshu-comments-page3-2026-12-29.md) |
| [已保存评论转 CSV](examples/xiaohongshu/comments_to_csv/README.zh-CN.md) | Python，无网络 | 离线通过 |
| [搜索抖音视频（v1）](examples/douyin/video_search/README.zh-CN.md) | Python、Node.js、cURL | [2026-12-30 真实验收通过](docs/acceptance/social-oauth-live-2026-12-30.md) |
| [读取抖音视频详情（v1）](examples/douyin/video_detail/README.zh-CN.md) | Python、Node.js、cURL | [2026-12-30 真实验收通过](docs/acceptance/social-oauth-live-2026-12-30.md) |
| [抖音关键词→作品清单→详情→CSV→选题材料](examples/douyin/keyword_to_video/README.zh-CN.md) | Python/Node.js 取数，Python 本地准备 | [保存的生产结果验收通过](docs/acceptance/douyin-content-workflow-2026-12-30.md) |
| [搜索快手作品（v1）](examples/kuaishou/video_search/README.zh-CN.md) | Python、Node.js、cURL | [2026-12-30 真实验收通过](docs/acceptance/social-oauth-live-2026-12-30.md) |
| [读取快手作品详情（v2）](examples/kuaishou/video_detail/README.zh-CN.md) | Python、Node.js、cURL | [2026-12-30 真实验收通过](docs/acceptance/social-oauth-live-2026-12-30.md) |
| [指定视频号内搜索（v1）](examples/wechat_channels/video_search/README.zh-CN.md) | Python、Node.js、cURL | [2026-12-30 真实验收通过](docs/acceptance/social-oauth-live-2026-12-30.md) |
| [读取视频号作品详情（v1）](examples/wechat_channels/video_detail/README.zh-CN.md) | Python、Node.js、cURL | [2026-12-30 真实验收通过](docs/acceptance/social-oauth-live-2026-12-30.md) |
| [关键词→一篇笔记→评论→CSV](examples/xiaohongshu/keyword_to_comments/README.zh-CN.md) | 串联以上配方 | [真实流程通过，CSV 15 行](docs/acceptance/xiaohongshu-2026-12-28.md) |
| [已保存评论→用户需求与内容选题](examples/xiaohongshu/comments_to_insights/README.zh-CN.md) | Python 准备；中英文 AI 提示词 | [本地验收通过，合成参考报告](docs/acceptance/xiaohongshu-comments-case-2027-01-02.md) |

API 配方仍使用合成响应；[真实验收回执](docs/acceptance/xiaohongshu-2026-12-28.md)记录了指定版本的
成功调用、同键重放、保存结果读取与真实 CSV 导出。另见[评论两页验收](docs/acceptance/xiaohongshu-comments-pagination-2026-12-29.md)
与[第三页回执](docs/acceptance/xiaohongshu-comments-page3-2026-12-29.md)，各回执仅代表对应日期的有界验证。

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

## 常见问题与反馈

遇到环境、鉴权、Credits、待完成任务、超时或限流问题，先看
[常见问题与恢复索引](docs/troubleshooting.zh-CN.md)。仍有问题时，按
[反馈模板创建 Issue](https://github.com/Kleardata-ai/kleardata-cookbook/issues/new?template=cookbook_issue.md)，
提供版本、最小复现与脱敏错误。

## 官方资源与支持

| 资源 | 适合查询什么 |
| --- | --- |
| [数据目录](https://kleardata.ai/data) | 数据源覆盖、数据对象与当前边界 |
| [API 产品](https://kleardata.ai/products/api) · [API 开发文档](https://docs.kleardata.ai/zh/api) | 应用、报表与自动化工作流接入 |
| [MCP / CLI 产品](https://kleardata.ai/products/mcp-cli) · [Agent 指南](https://docs.kleardata.ai/zh/agent) | Agent 配置、授权与工具使用 |
| [研究案例](https://kleardata.ai/research) · [使用教程](https://kleardata.ai/blog) | 已发布研究、证据与数据分析方法 |
| [价格](https://kleardata.ai/pricing) · [控制台](https://dashboard.kleardata.ai/) | 当前方案、访问权限与账户设置 |
| [Discord 社区](https://discord.gg/Dh9dtecpYE) · [support@kleardata.ai](mailto:support@kleardata.ai) | 产品问题与账户支持 |

希望先了解数据如何支持研究，可以阅读官网的
[新品机会研究案例](https://kleardata.ai/research/market-research-new-product-development)。
产品介绍与资源链接依据[官网](https://kleardata.ai/zh)和[文档索引](https://docs.kleardata.ai/llms.txt)，
核对日期为 **2026-12-31**；当前覆盖、价格与接入条件由官方页面持续维护。

## 开发与贡献

Python 检查需要 Python 3.12+ 和 [uv](https://docs.astral.sh/uv/)。
JavaScript 检查需要 Node.js 22+，无需安装 npm 依赖。

```sh
uv sync --frozen --group dev
uv run --frozen python -m pytest -q
uv run --frozen ruff check .
uv run --frozen ruff format --check examples tests scripts
npm test
uv run --frozen python scripts/check_docs.py
```

[Cookbook CI 工作流](.github/workflows/ci.yml)会在每个 PR 和 main 上使用 Python 3.12、
Node.js 22 运行上述检查，不需要 API Key，也不执行付费取数。
文档检查覆盖 JSON、行内本地链接目标与 shell 语法，不访问外链或执行示例中的命令。

测试模拟 HTTP，不执行 API 采购。架构、配方模板、语言策略和后续阶段见
[贡献指南](CONTRIBUTING.md)。

## 许可证

[MIT](LICENSE)。
