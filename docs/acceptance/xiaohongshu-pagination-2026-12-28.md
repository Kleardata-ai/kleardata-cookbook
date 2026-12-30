# Search and comments pagination acceptance — 2026-12-28

[Cookbook](../../README.md) · [Pagination guide](../../examples/xiaohongshu/pagination/) · [Later comments page-3 qualification](xiaohongshu-comments-page3-2026-12-29.md)

**Historical partial observation, not the current merge qualification.** Environment: KlearData production,
`https://api.kleardata.ai`. Request implementation: `d23790cfd17e66dc6d527275799f0feff7c65019`.
Python 3.12.12 and Node.js 22.22.3 were used. Previously paid first-page results
were reread without a new purchase; their business data and request identity matched.
This receipt covers search and top-level comments pagination.

| Check | Result | New customer charge |
| --- | --- | --- |
| Search v2, page 2 | Passed: 20 new notes, no overlap with the 20 first-page note IDs | 8 Credits |
| Comments v1, page 2 | Accepted as HTTP 202, then closed with HTTP 409 and stop instructions; no usable page returned | 0 Credits |

## Successful coverage

The search request copied the **complete** `meta.next_input` from its saved first
page. Node.js submitted the new page; Python replayed the exact same body and key.
The saved-result GET and cross-language replay returned identical business data,
operation identity, request identity and charged Credits. The response included a
further next input, which was not followed within this bounded test.

## Blocked coverage

The comments request used the unchanged complete next input, including its original
note ID and cursor, on the specified v1 route. Its original task was read according
to the server's polling guidance until the terminal response required
stop/none/keep/max_attempts=0.

No replacement key was used to repurchase this failed request. Failure is not an
empty comments result. Second-page comments CSV export could not be tested
without a successful business response. Original request identities and responses
remain private; this receipt records observed status, recovery and billing.

## Budget and validation

The two requests documented here contributed **8 Credits** to the acceptance
batch's total charged-Credit increase, with **zero remaining reservation** at the
end of that batch. Only the successful search continuation was charged.
The original batch ceiling was four requests / 32 Credits; a ceiling does not
imply all requests were purchased.

Offline checks recorded Python **115**, Node.js **66**, and **20** executable
pagination-guide controls for valid/full input, null, empty, array and
existing-output cases. They do not establish production success for the blocked
comments request. The pagination guide was still draft at that time.

## 中文结论

搜索 v2 第二页通过，新增 20 篇，与首屏无重复，同键重放及保存结果一致。
评论 v1 第二页在受理后以 409 关闭，未取得数据，未新增扣费，未生成该页 CSV。
本页记录的两笔调用合计扣费 8 Credits；当时整批结束时预留为 0。
不能把离线测试通过写成整体真实验收通过。

## Explicit comments retry — 2026-12-29 (Asia/Shanghai)

The maintainer explicitly requested another attempt. The prior comments task was
confirmed terminal before a newly authorized request used a fresh idempotency key.
Source checked: `ee90f332d1beb73ed769a3fca126e7e32d0eed1a`; the HTTP implementation
and API versions were unchanged. No search page was purchased again.

Comments v1 page 2 used the exact same note and complete continuation input as the
prior attempt. It was accepted as HTTP 202, then ended with HTTP 409 and
stop/none/keep/0. It returned no usable business data. No further paid retry was
submitted in this observation.

This retry added **0 charged Credits**; key-scoped statistics showed **0 remaining
reservation** after the retry batch. Previous charges remain unchanged.
Second-page comments CSV validation therefore remained unverified at that point.

维护者于 2026-12-29 要求重试后，评论续页使用原输入和新键再次执行，仍为 202 转 409。
未取得数据、新增扣费 0，重试批次结束时预留 0；未重复购买搜索。
旧失败记录予以保留；这轮重试不构成成功取数验收。
