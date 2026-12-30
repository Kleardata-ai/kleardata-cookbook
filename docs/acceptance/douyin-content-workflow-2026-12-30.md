# Douyin keyword-to-content workflow acceptance — 2026-12-30

[Cookbook](../../README.md) · [English recipe](../../examples/douyin/keyword_to_video/) · [中文配方](../../examples/douyin/keyword_to_video/README.zh-CN.md)

**Accepted locally on synthetic and saved KlearData production responses.**
The original search v1 and selected detail v1 calls were verified in the
[dated production receipt](social-oauth-live-2026-12-30.md). This acceptance reread
those private files and made **no new API request or purchase**. It does not claim
fresh live availability or acceptance of an external AI model.

## What was exercised

The local Python entrypoint reads one saved search and up to one selected detail,
validates source identities and metrics, and creates a new directory containing
`videos.csv` and `analysis-input.json`. The existing Python/Node.js API entrypoints
and their budget/recovery behavior are reused. CSV formula protection is shared
with the existing local exporter instead of implementing it again.

Both English and Chinese guide selection snippets were executed verbatim with
synthetic files and temporary output paths. They used the same search parser as
the exporter and produced the expected exact-ID detail request with an 8-Credit
cap, without submitting it. Both documented synthetic CLI runs completed.

| Input | Search records | Excluded related-search cards | Unique videos | Selected details | CSV snapshot rows |
| --- | --- | --- | --- | --- | --- |
| Committed synthetic fixtures | 4 | 1 | 3 | 1 | 4 |
| Saved KlearData production responses | 8 | 1 | 7 | 1 | 8 |

The production sample had seven video records plus one related-search card, not
eight videos. The card was identified by its observed type/doc_type and related
word list. Its presence is counted; unknown layouts still fail. The selected
detail matched an actual search video. Its row is a separate snapshot, not an
extra unique video, and counters from the two snapshots are never merged.

The saved production CLI output was checked independently against source IDs,
descriptions, publication timestamps and all five exported counters. Source JSON
SHA-256 digests stayed unchanged. Repeating the CLI refused the existing output.
All real payloads and generated files remain private; committed descriptions,
IDs, counters and links are synthetic. Existing search/detail charges were 17 + 2
Credits; this local step added **0 Credits**.

## Boundary checks

Tests cover the two supported list layouts, null alternates, the recognized
non-video card and rejection of unknown/malformed records. Explicit empty search
results produce a header-only CSV and zero-video material without a detail.
Missing lists, failed/pending envelopes, invalid settlement metadata, keyword or
selected-ID mismatches, duplicate IDs and malformed statistics are rejected.

Missing/null metrics remain blank in CSV and null in analysis JSON; returned zero
stays zero. Formula-like CSV cells are protected while JSON retains the original
text. Author/credential sentinels are excluded from the selected projection.
Existing files are preserved; an output write failure cleans only the new bundle.

The English and Chinese reference reports are authored synthetic examples.
Their source quotes, snapshot references, coverage counts and metric statements
are checked against fixtures. The prompts require source citations, distinguish
observations from recommendations and exclude unsupported exposure, sales or
performance conclusions. No model-generated report quality is implied.

## 中文结论与未验收项

本地完整流程已用合成文件及保存的 KlearData 生产响应验证：生产搜索的 8 条记录中包含
7 条作品和 1 张相关搜索卡片，选中详情仍是已有作品，CSV 共 8 行快照。
缺失指标没有补成 0，原始 JSON 保持不变；本轮不新增 API 调用或费用。

未重新采购实时数据、追加页面、下载或播放媒体，也未调用外部 AI 模型。
参考分析报告为合成示例，客户端兼容性与模型质量需要单独验收。

## Executed repository checks

Python 3.12.12: **340 passed**, including 54 new workflow/report boundary cases.
Node.js 22.22.3: **204 passed**, none skipped. Ruff lint and format, all **112**
tracked Markdown/JSON checks and whitespace checks passed. Staged-file privacy
and generated-output ignore checks also passed. These checks made no paid call.
