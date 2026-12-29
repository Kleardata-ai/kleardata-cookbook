# Comments v1 third-page acceptance — 2026-12-29

[Cookbook](../../README.md) · [Pagination steps](../../examples/xiaohongshu/pagination_and_replies/) · [First two pages](xiaohongshu-comments-pagination-2026-12-29.md)

**Third page passed in KlearData production**, `https://api.kleardata.ai`.
The saved first two pages were reread without a new purchase; business data,
operation, original request identity and charged Credits matched their retained
results. Page 3 copied the current complete `meta.next_input` from saved page 2,
including the same note ID, cursor and sort, using a fresh key and an 8-Credit cap.

| Check | Result |
| --- | --- |
| Third page, Node.js | HTTP 200; 15 comments; 15 new IDs; no overlap with the prior 30 IDs |
| Retained three-page set | 45 distinct comment IDs in this bounded observation |
| Third-page saved read | Same business data, operation, original request identity and charge |
| Python same-key replay | Matched the Node.js primary result without another purchase |
| Local third-page CSV | 15 rows; original JSON preserved |
| Third-page charge | 5 Credits; zero remaining reservation |

The live request implementation was `304db1e82435049f8b011440a82fabd6f6faf512`.
Runtimes were Python 3.12.12 and Node.js 22.22.3. This documentation-only change
uses main's existing comments clients with the same published route, inputs,
idempotency and response contract; reply-specific client changes are held separately.
The first two pages' earlier 10-Credit charge is not included again.

This follow-up had a 24-Credit ceiling for up to three new logical requests.
Only two were submitted: the successful third comments page and a separate failed
reply request, which added no charge. The batch's charged-Credit increase was 5,
with zero reservation. Reply retrieval did not pass and is not qualified by this
receipt. No fourth comments page or second reply page was purchased.

Further comments next input was returned and not followed. New IDs prove actual
continuation in this case; has_more and a cursor alone would not. Live ranking,
page size and availability can change. This is one note at one date, not a claim
of full platform coverage. Request identities, real payloads and the CSV remain
private; fixtures remain synthetic. No source connection details are published.

Search v2 page 2 was previously observed in the [historical receipt](xiaohongshu-pagination-replies-2026-12-28.md).
Those original failed comments/reply attempts remain historical outcomes. The
successful continuation here does not relabel an old failed task or its replay.

## 中文结论

评论第三页返回 15 条，全部是前两页之外的新 ID；三页合计 45 个独立 ID。
结果读取与跨语言同键重放一致，CSV 为 15 行。第三页新增扣费 5 Credits，预留 0。
回复首屏本轮仍失败，未继续第二页回复；不将回复写成已验收。

## Cookbook verification

The final pagination change contains documentation only. Python 119 tests,
Node.js 56 tests, Ruff lint/format, 20 executable Python/Node.js guide controls,
297 local Markdown targets, 80 shell blocks and `git diff --check` passed.
The controls preserve the complete next input and original source, reject null,
missing, empty, array/string/number and malformed-container inputs, and preserve
an existing output file. Reply runtime changes and tests are kept in a separate
unaccepted draft. No additional paid request was made during these local checks.
