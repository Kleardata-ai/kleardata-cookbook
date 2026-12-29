# Pagination and replies acceptance — 2026-12-28

[Cookbook](../../README.md) · [Pagination guide](../../examples/xiaohongshu/pagination_and_replies/) · [Later comments page-3 qualification](xiaohongshu-comments-page3-2026-12-29.md)

**Historical partial observation, not the current merge qualification.** Environment: KlearData production,
`https://api.kleardata.ai`. Request implementation: `d23790cfd17e66dc6d527275799f0feff7c65019`.
Python 3.12.12 and Node.js 22.22.3 were used. Previously paid first-page results
were reread without a new purchase; their business data and request identity matched.

| Check | Result | New customer charge |
| --- | --- | --- |
| Search v2, page 2 | Passed: 20 new notes, no overlap with the 20 first-page note IDs | 8 Credits |
| Comments v1, page 2 | Accepted as HTTP 202, then closed with HTTP 409 and stop instructions; no usable page returned | 0 Credits |
| Replies v1, page 1 | Independently tested using a parent from the confirmed first comments page; HTTP 202 then terminal HTTP 409, no usable replies returned | 0 Credits |
| Replies v1, page 2 | Not attempted after the first reply request failed | Not purchased |

## Successful coverage

The search request copied the **complete** `meta.next_input` from its saved first
page. Node.js submitted the new page; Python replayed the exact same body and key.
The saved-result GET and cross-language replay returned identical business data,
operation identity, request identity and charged Credits. The response included a
further next input, which was not followed within this bounded test.

## Blocked coverage

The comments request used the unchanged complete next input, including its original
note ID and cursor. The independent reply request used that same note and a real
first-page parent with reported replies. Both endpoints followed the specified v1
routes. Their original tasks were read according to the server's polling guidance
until the terminal response required stop/none/keep/max_attempts=0.

No replacement keys were used to repurchase either failed request. Failure is not
an empty comments/replies result. Second-page comments CSV export and reply
continuation could not be tested without successful business responses.

The specific backend cause is not established by this customer-facing terminal
status. Production execution receipts are required to diagnose it. Original request
identities and responses are retained privately outside this repository; no API
keys, real comment bodies, or internal diagnostic codes are published here.

## Budget and validation

Three new logical requests were submitted under the four-request / 32-Credit batch
ceiling. Key-scoped statistics confirmed a charged-Credit increase of **8** and
**zero remaining reservation**; only the successful search continuation was charged.
The unused fourth request was not spent after the stop responses.

Offline checks passed separately: Python **115**, Node.js **66**, and **20**
executable pagination-guide controls for valid/full input, null, empty, array and
existing-output cases. They do not establish production success for the blocked
endpoints. At that time, the combined reply client and pagination guide remained draft until
the required live coverage could pass.

## 中文结论

搜索 v2 第二页通过，新增 20 篇，与首屏无重复，同键重放及保存结果一致。
评论 v1 第二页与回复 v1 第一页均在受理后以 409 关闭，未取得数据，未新增扣费。
本轮实际扣费 8 Credits、预留为 0；未继续回复第二页或生成评论第二页 CSV。
仍需定位这两项生产请求的执行失败，不能把离线测试通过写成整体真实验收通过。

## Explicit retry — 2026-12-29 (Asia/Shanghai)

The maintainer explicitly requested another attempt. The prior tasks were confirmed
terminal before creating two newly authorized requests with fresh idempotency keys.
Source checked: `ee90f332d1beb73ed769a3fca126e7e32d0eed1a`; the HTTP implementation
and API versions were unchanged. No search page was purchased again.

Both comments v1 page 2 and replies v1 page 1 used the exact same request inputs as
the prior attempts, preserving the note, parent and complete continuation context.
Both were accepted as HTTP 202, then ended with HTTP 409 and stop/none/keep/0.
Neither returned usable business data. No further paid retry was submitted.

Key-scoped statistics confirmed **0 additional charged Credits** and **0 remaining
reservation** for these two attempts. Previous charges remain unchanged. Reply
continuation and second-page comments CSV validation therefore remain unverified;
the combined draft was not qualified for merge at that point.

维护者于 2026-12-29 明确要求重试后，使用新键各重试一次评论续页和回复，输入未改变。
两项仍为 202 转 409，未取得数据；本次新增扣费 0、预留 0，未重复购买搜索。
旧失败记录予以保留，生产失败的具体原因仍需服务端执行证据。
