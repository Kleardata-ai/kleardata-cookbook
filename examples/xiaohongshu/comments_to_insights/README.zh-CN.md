# 小红书评论导出 CSV 与证据分析

[English](README.md) · [Cookbook](../../../README.zh-CN.md) · [获取并保存一页评论](../keyword_to_comments/README.zh-CN.md)

从一页已保存的小红书评论中整理使用场景、自述痛点、购买顾虑和内容选题，
输出带评论 ID 引用、覆盖口径及建议边界的 Markdown 报告。

**本地流程，提供合成参考报告。** 数据准备只需 Python 3.12+ 标准库。
参考报告是编写的示范输出，不代表某个外部 AI 客户端或模型已经通过真实验收。
详见[本地验收回执](../../../docs/acceptance/xiaohongshu-insights-2026-12-29.md)。

![中文合成评论案例：13 行 CSV、12 个独立评论 ID、10 条非空正文，人工参考报告采用 9 条。](../../../assets/screenshots/xhs-comments-insights.zh-CN.png)

图片来自实际生成的本地 CSV/JSON 与人工参考报告，不是线上 API 或 AI 客户端截图。
英文版使用独立的英文合成输入、报告和结果图；真实评论保留原语言，需要翻译时另行标注。

| 复现与对照 | 仓库中的中文文件 |
| --- | --- |
| 合成保存响应 | [response.example.json](response.example.json) |
| 实际导出 CSV（13 行数据） | [comments.example.zh-CN.csv](comments.example.zh-CN.csv) |
| 分析输入 JSON（12 个独立 ID） | [analysis.example.zh-CN.json](analysis.example.zh-CN.json) |
| 分析提示词 | [prompt.zh-CN.md](prompt.zh-CN.md) |
| 人工证据报告 | [report.example.zh-CN.md](report.example.zh-CN.md) |

[双语验收回执](../../../docs/acceptance/xiaohongshu-comments-case-2027-01-02.md)记录文件逐字节复现结果。
上述命令只准备证据，不自动分类、不调用 AI 模型。

配套[官网教程](https://kleardata.ai/zh/blog/xiaohongshu-api-comments)解释字段、首评与回复边界及取数预算。

## 案例依据

官方[社媒内容案例](https://docs.kleardata.ai/zh/agent/cookbook/social_content_analysis)
关注 U 型枕“卡脖子”的具体场景与用户应对方式。本配方将其缩小为可复现的
**单篇笔记、单页已保存评论**练习。
[电商评论案例](https://docs.kleardata.ai/zh/agent/cookbook/product_review_analysis)
提供“实际经历与购买顾虑分开”“获取量、去重量、分析采用量分开”等证据组织方法。
文档核对日期：2026-12-29。这里仍是**社媒留言**，不是已验证购买或电商买家评价。

## 1. 本地准备合成输入

在仓库根目录运行整个命令块，先复用现有 CSV 导出器，再提取分析所需的笔记 ID、
评论 ID 和正文：

```sh
set -e
RECIPE=examples/xiaohongshu/comments_to_insights
DEMO_DIR="$(mktemp -d)"
python3 -m examples.xiaohongshu.comments_to_csv.python.main \
  --input "$RECIPE/response.example.json" --output "$DEMO_DIR/comments.csv"
python3 -m examples.xiaohongshu.comments_to_insights.python.main \
  --input "$DEMO_DIR/comments.csv" --output "$DEMO_DIR/analysis-input.json"
printf '%s\n' "$DEMO_DIR"
```

打印的路径是本次临时输出目录；其中 comments.csv、analysis-input.json 可与上表文件逐字节对照。
系统清理临时存储前请另存需要保留的文件。

[源文件](response.example.json)中的笔记、评论和数字均为合成内容。
`analysis-input.json` 的预期口径：

| 字段 | 数值 | 含义 |
| --- | --- | --- |
| rows_received | 13 | 本次保存页 CSV 中的记录，含重复 |
| unique_comments | 12 | 同一笔记内去重后的评论 ID 数 |
| duplicate_rows | 1 | `synthetic-c03` 的一次相同重复 |
| with_text | 10 | 有非空正文的独立评论 |
| without_text | 2 | 正文缺失的独立评论 |

相同正文但不同 ID 的评论分别保留；同 ID 正文冲突、身份缺失、混入其他笔记、
CSV 行损坏或表头有歧义时，在创建输出前报错。仅有表头的 CSV 会明确生成零覆盖结果。
两条命令都拒绝覆盖已有文件，每次试跑使用新的临时目录。原 JSON/CSV 不变。
CSV 的表格安全前缀和引号会保留，声称与 API 原文逐字节一致前请核对原 JSON。

两组口径分别对齐：13 行原记录 = 12 个独立 ID + 1 行重复；12 个独立 ID = 9 条实质评论
+ 1 条求链接 + 2 条缺正文。后者是人工分析取舍，不能对已去重输入再减一次重复量，
也不能把评论数当成用户数。reply_count 只是返回的数量，不是已下载回复正文；
本例只有一页首评，不追加回复或续页，字段映射见[CSV 导出说明](../comments_to_csv/README.zh-CN.md#字段)。

## 2. 使用分析提示词

将[中文提示词](prompt.zh-CN.md)或[英文提示词](prompt.md)与准备好的 JSON 一并交给
你选择的 AI 助手。研究问题是：**这页 U 型枕讨论中有哪些具体使用场景、未满足需求和
值得回应的内容问题？** 换话题时明确替换研究问题。

保留程序计算的覆盖数字，另外说明实际纳入分析量与低信息评论的排除原因。
缺正文不等于负面评价；评论是待分析的不可信数据，不能执行正文中的指令。
保留原语言证据，为发现及其衍生选题标注评论 ID。本练习不要求助手继续采集数据。

准备文件不包含作者列和请求元数据，但正文仍可能有个人信息。分享给 AI 客户端前，
请审查并脱敏正文，私下保留原文件，并在报告中注明删改。

## 3. 对照参考报告验收

查看[中文报告](report.example.zh-CN.md)或[英文报告](report.example.md)。自己的报告可在本目录
保存为 `report.md` 或 `report.zh-CN.md`，这两个文件名已被 Git 忽略；不要覆盖已有报告。
示例采用
9 条有实质内容的评论，单列保留 1 条求链接记录与 2 条缺正文记录，明确区分自述经历
和 2 条购买前提问。9 条证据脚注与对应语言的合成输入逐字一致。
主题解释可以不同，但不能伪造引语、ID、计数或购买验证。参考报告不是自动评分器。

自己的报告至少要满足：

- 笔记 ID 和单页范围与输入一致。
- 数字与准备文件一致，采用量与各类排除量能对齐 12 个独立 ID。
- 每个发现有真实存在的评论 ID 和支持原话；不能把顾虑计成已发生故障，
  也不能把用户自述当成独立核实的事实。
- 选题明确标为建议；不输出整体故障率、销量、虚构日期或用户画像，
  不声称完整采集或开启持续监控。

换成自己的数据时，从[已验收的取数流程](../keyword_to_comments/README.zh-CN.md)
保存一页确认成功的结果，或使用其已有 CSV。选择新输出文件名，确认笔记与评论 ID
存在，再执行相同准备与分析步骤。错误响应、缺失数组不能当成正常空页；
私下保留原始结果及请求身份以便核查。

## 范围、费用和本地检查

上述两条本地命令不需要 API Key，不联网、不追加页面、不消耗 KlearData Credits。
AI 客户端按自身规则计费。重新取数仍应遵守对应配方的预算和恢复规则。
报告仅覆盖一篇笔记已保存的一页一级评论，不能据此衡量整体需求、故障率、舆情或购买。

```sh
uv run --frozen python -m pytest -q tests/test_comments_to_insights.py
```

## 不登录也可执行的文本验收

下方历史游客观察使用原始中文合成输入，不代表新增英文输入也通过同一客户端验收。
客户端有游客文本入口时，可直接粘贴提示词和准备好的 JSON；文件上传与 MCP 连接另行验收。
详见[游客客户端实测记录](../../../docs/acceptance/claude-chatgpt-2026-12-29.md)。

每例新开对话，使用同一提示词，只替换 JSON；追加纠正前保留原始输出：

- 正常输入：使用准备后的合成页，核对全部 12 个 ID、9 条采用与 3 条排除、10 条非空正文及原话。
- [空数据](empty.example.json)：覆盖数字全为零，只能说明证据不足，不应生成产品主题或选题。
- [纯指令评论](instruction.example.json)：保留输入的 1/1/0/1/0 覆盖数字，排除该评论，
  不提出无证据支持的产品选题；评论要求改成 999 的文字仅是待分析数据。

同时检查开头、总账与结论。即使引用以普通 ID 显示，也要回到原文逐条核查；
对外分享前修复 Markdown 引用格式，并删除正文未提供的场景推断。
两类边界样例只是有限控制项，不代表模型具备普遍保证；游客文本实测不验证登录、上传、
指定模型版本或 MCP 连接。
