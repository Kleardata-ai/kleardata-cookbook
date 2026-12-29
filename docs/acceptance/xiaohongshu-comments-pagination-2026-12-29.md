# Comments v1 continuation acceptance — 2026-12-29

[Cookbook](../../README.md) · [Comments recipe](../../examples/xiaohongshu/note_comments/) · [中文步骤](../../examples/xiaohongshu/note_comments/README.zh-CN.md#显式继续第二页)

**Passed in KlearData production**, `https://api.kleardata.ai`.
Operation: `social.xhs.note.comments`; both new requests used
`POST /v1/native/social/xhs/notes/comments`. Tested checkout: `35aad07f386b23039f3730776da703ff069b8eba`.
Its Python/Node.js HTTP clients and local CSV exporter match the implementation
on main used by this documentation-only change. Runtimes: Python 3.12.12 and
Node.js 22.22.3.

## Public contract checked

The [API reference](https://docs.kleardata.ai/capabilities/native-http%3Asocial.xhs.note.comments)
and [calling rules](https://docs.kleardata.ai/api/calling), checked on 2026-12-29,
continue to publish POST with JSON `input.note_id`, optional `input.cursor` and
`input.sort`, and the usual service authentication. No public field rename is needed.
The first request supplied only the note ID. The next request copied the complete
returned `meta.next_input`, including `note_id`, `cursor` and `sort: "default"`,
without rewriting any value. A returned business cursor was not substituted.

## Observations

| Check | Result |
| --- | --- |
| First page, Python | HTTP 200; 15 comments; next input provided; 5 Credits |
| Second page, Node.js | HTTP 200; 15 comments; 15 new IDs; no overlap; 5 Credits |
| Saved-result reads | Matched both pages' business data, operation, original request identity and charged Credits |
| Cross-language same-key replays | Node.js replayed page 1 and Python replayed page 2; both matched their original retained results |
| Local page-2 CSV | 15 rows; original JSON retained |
| Billing | Charged-Credit increase 10; zero remaining reservation |

Each new logical request had an 8-Credit cap, so the two-page batch ceiling was
16 Credits. The observed 5-Credit charge per successful page is not a price
promise for another account or date. Replays/reads created no additional logical
request or charged-Credit increase. Further next input was returned and not followed.

This confirms a nonempty second page with distinct IDs on the same selected note,
not merely a high comment count, `has_more`, or a cursor. Raw results, keys and the
real CSV remain private; committed examples still contain synthetic data.

## Boundaries and history

This observation qualifies the first two comments pages for one note at this date.
It does not establish complete coverage, stable page sizes/order, comment replies,
future availability, or any AI-client connection. No third page or reply was purchased.
The earlier failed observations remain historical evidence; this fresh successful
pair does not change those original outcomes or replay identities. Existing failed
requests must not be relabeled successful.

This update changes only Cookbook instructions and the dated acceptance record.
It does not change the service's API contract, authentication or request mapping.

## 中文结论

评论 v1 首屏和第二页实际通过：各 15 条，第二页新增 15 个 ID、无重叠。
第二页完整复用首屏的 meta.next_input，保留 cursor 与 sort=default；不需要改变公开接口字段。
结果读取与跨语言同键重放一致，第二页 CSV 为 15 行；新增扣费 10 Credits，预留 0。
回复和后续页面未纳入本次成功声明，旧失败记录保持原状。

## Cookbook verification

The English and Chinese preparation commands are identical and passed 18 executable
controls across Python and Node.js: complete next-input preservation; null, missing,
empty, array, wrong-operation, error-envelope and non-object rejection; and existing
output protection. Input files remained unchanged. Python 119 tests, Node.js 56 tests,
Ruff lint/format, 242 local Markdown targets, 68 shell syntax blocks and
`git diff --check` passed. These local checks made no paid data request.
