# Replies v1 acceptance — 2026-12-29

[Reply recipe](../../examples/xiaohongshu/comment_replies/) · [中文配方](../../examples/xiaohongshu/comment_replies/README.zh-CN.md)

**Live retrieval blocked; do not mark this draft accepted.** Environment: KlearData
production, `https://api.kleardata.ai`. Operation: `social.xhs.comment.replies`,
`POST /v1/native/social/xhs/comments/replies`. Tested request implementation:
`304db1e82435049f8b011440a82fabd6f6faf512`. The live reply primary client was Python 3.12.12. The Node.js 22.22.3 reply client
was checked offline; successful cross-language reply retrieval remains unverified.

A parent was selected from a confirmed retained comments page on the same note.
It had a nonempty ID and reported **71 replies**. The request preserved that note
and parent ID, omitted optional start for the first page, used a fresh key and an
8-Credit request cap. It was accepted as HTTP 202 and later closed with HTTP 409,
without usable business data. The original task was read to terminal; no replacement
key or second reply page was submitted after stop instructions.

The API did not return a usable replies array. This failed request is not a
successful empty page or a normal end-of-thread signal. Keep the original task
identity for recovery, and qualify the reply example only after successful data
retrieval and continuation checks.

The failed reply request added **0 charged Credits**. Billing checkpoints confirmed
zero remaining reservation. A separate successful comments continuation in the
same bounded batch cost 5 Credits; it is not evidence that reply retrieval passed.
The next reply page, successful result replay and useful reply data remain unverified.

The draft client still sends a single bounded request, preserves both required
identities and complete validated continuation input, and reports rejection or
unknown outcomes without automatic retry or version switching. Its offline tests
are separate evidence and do not override the failed production outcome.

Request identities, real note/comment IDs and payloads remain private. No credential or real comment is committed. Require a successful
nonempty first reply page, then a distinct next page when provided, before marking
this feature live verified. Saved reads and same-key cross-language replay also
need successful business results for those checks.

## 中文结论

回复 v1 首屏由 HTTP 202 受理后以 HTTP 409 结束，未取得数据，不能视为正常空回复。
所选父评论来自已确认的一级评论首屏，报告 71 条回复。该计数不能替代实际取到回复。
失败请求新增扣费 0、预留 0，未继续第二页回复。当前草稿等待成功取数与续页验收。

## Local verification

Python 130 tests and Node.js 66 tests passed, including required-parent validation,
exact v1 routing, complete start forwarding, rejection/pending/transport handling,
and refusal to export reply envelopes as top-level comments. Ruff lint/format,
281 local Markdown targets, 76 shell blocks and `git diff --check` passed.
These offline results do not qualify live reply retrieval.
