# Xiaohongshu acceptance — 2026-12-28

[Cookbook](../../README.md) · [中文入口](../../README.zh-CN.md) · [Workflow](../../examples/xiaohongshu/keyword_to_comments/)

**Passed in KlearData production**, `https://api.kleardata.ai`, on 2026-12-28.
Tested request implementation: `f7493b86e8967f714f2a4f0c27b0d2c54d3634fa`.
The final documentation and fixture follow-up does not change those HTTP clients.
Runtime versions: Python 3.12.12 and Node.js 22.22.3.

| Operation | HTTP path | Primary / same-key replay | Observed Credits |
| --- | --- | --- | --- |
| `social.xhs.note.search.v2` | `/v2/native/social/xhs/notes/search` | Python / Node.js | 8 |
| `social.xhs.note.detail.v2` | `/v2/native/social/xhs/notes/detail` | Node.js / Python | 8 |
| `social.xhs.note.comments` | `/v1/native/social/xhs/notes/comments` | Python / Node.js | 5 |

Each new logical request had an 8-Credit cap. Three version-correct requests used
**21 of the authorized 24 Credits**. These are observed acceptance charges, not a
price promise for another account or date. Existing quotes and current prices govern.

## Observed results / 实际结果

- Search returned 20 note candidates. One note was selected for both later steps.
- Detail returned the selected ID with nonempty title and body.
- Comments returned 15 records; the real local CSV export contained exactly 15 rows.
- Every saved-result GET returned HTTP 200 with the same business data, operation,
  original request identity, and charged Credits as its POST response.
- Every cross-language same-key POST replay returned that same result and identity.
- Key-scoped billing statistics showed exactly one charged call for each operation,
  a total charged-Credit increase of 21, and zero remaining reserved Credits.

搜索与详情使用 v2，评论使用 v1，三个步骤的笔记 ID 一致。Python 与 Node.js 分别执行真实
请求或同键重放；保存结果与原业务数据一致，15 条评论成功导出。重放和结果读取未增加收费。
原始回执、请求身份和真实 CSV 保留在仓库外；本仓库响应文件仍使用合成内容。

## Recovery correction / 恢复读取修正

The result-read route remains `/v1/native/results/{query_id}` for all three operations.
Successful `meta.request_id` currently has the presentation form `kleardata-<query_id>`;
remove exactly that literal prefix when building the URL. A pending `job_id` already
contains the raw business ID. Keeping the original response ID intact in saved JSON
and CSV preserves traceability.

A GET using the prefixed display ID returned 404. A GET using the corresponding raw
ID returned 200 with identical data and metadata. This distinction is reflected in
both running guides; HTTP endpoint version and display prefixes are separate concerns.

## Scope and limits / 验收范围

This verifies one search page, one selected note, and one top-level comments page.
It does not establish complete platform coverage, pagination, comment replies,
future availability, or any AI client's interface integration. cURL commands were
syntax-checked but were not a third live execution client.

An earlier mistakenly selected search v1 request ended without usable data and
charged zero Credits. Its outcome was not used as evidence about v2. The successful
version-correct run above is the qualification for this cookbook workflow.
