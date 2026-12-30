# Social API and OAuth live acceptance — 2026-12-30

[Cookbook](../../README.md) · [API Key and OAuth](../../quickstarts/oauth.md) · [中文接入](../../quickstarts/oauth.zh-CN.md)

Environment: **KlearData production**, `https://api.kleardata.ai`.
Authentication: an existing user-authorized OAuth connection. All data and
credentials stayed in private local storage; no real result payloads or IDs are
included here.

## Observed API outcomes

| Capability | Observed business result | Credits charged |
| --- | --- | --- |
| social.douyin.video.search · v1 | Eight records; selected an exact video ID | 17 |
| social.douyin.video.detail · v1 | Returned the selected video's exact ID | 2 |
| social.kuaishou.video.search · v1 | Eleven records; Python preserved the exact numeric photo ID | 17 |
| social.kuaishou.video.detail.v2 · v2 | One photo; exact ID matched the selected record | 3 |
| social.wechat_channels.video.search · v1 | Twenty items within the specified finder username | 17 |
| social.wechat_channels.video.detail · v1 | Exact ID matched a previously verified independent reference | 17 |

Channels search was within one known channel, not global search. Its detail test
used a separately known valid reference; a search doc_id was not converted into
an object_id. Kuaishou's numeric ID exceeded JavaScript's safe-integer range:
Python selected it losslessly and supplied the exact string for detail. The
Node.js preview must still reject unsafe numbers; response text remains intact.
Douyin's observed records were under `data.data.data[].aweme_info`, with
`aweme_list=null`; a null alternate list did not mean an empty successful page.

For each of the six successful operations, a saved-result GET matched the full
response. Python and Node.js replayed the original input with the original key
and matched the complete response, request identity and charge metadata. Those
replays caused no additional charge. These were replay checks, not two purchases
per language.

The six operations listed here charged **73 Credits** in total. Wallet debit
and usage increase for the acceptance batch both equaled 73, within the
88-Credit batch limit. Final reservations were **0**.

Initial caps of 16 for Douyin search and 8 for each Channels operation were
rejected before purchase: the current quote was 17 for each. These preflight
rejections cost 0. Budgets were explicitly corrected while retaining each
original key and staying within the batch limit. The example files now use
17 for these operations. Caps are not price promises or purchase authorization;
check the current quote and permissions before submitting.

## Authentication evidence

Both new Python and Node.js OAuth entrypoints successfully read production
`/v1/usage` with the same saved connection. Refresh of the existing connection
succeeded and the rotated pair was saved atomically. Token files use 0600
permissions; neither tokens nor full error responses were printed.

Offline tests cover state and callback ambiguity, malformed URLs, token-pair
rotation, failed saves, credential-source conflicts, expired/foreign records,
form refresh failures, a bounded refresh after a usage GET returns 401, and no
automatic refresh or retry of paid requests. Existing API-key tests remain in CI.

**Not checked:** a fresh browser login/consent flow, a newly issued API key,
author APIs, additional search pages, or media playback/download.
These observations establish this dated sample, not continuous availability.

## 中文结果

KlearData 生产环境下，抖音、快手、视频号的搜索与详情共六个接口已完成真实取数、
作品身份核对、保存结果读取及 Python / Node.js 原键回放。总扣费 73 Credits，回放未重复扣费，
最终预留为 0。视频号详情使用独立的历史有效引用，不承诺可直接用搜索 doc_id 获取详情。

两种语言的 OAuth 用量读取已真实通过；首次浏览器授权仍未重验。

## Executed repository checks

Python: **286 passed**. Node.js: **204 passed**, none skipped. Ruff lint and format,
105 tracked Markdown/JSON document checks, and whitespace checks passed. These
checks use synthetic HTTP and do not purchase data. Public-file scans found no
real credentials, result identifiers or private connection details.
