# Kuaishou and WeChat Channels API examples — offline scope, 2026-12-29

[Cookbook](../../README.md) · [Kuaishou](../../examples/kuaishou/) · [WeChat Channels](../../examples/wechat_channels/) · [Common API setup](../../examples/README.md)

**Offline tested; live retrieval pending.** All fixtures are synthetic. No new
paid API request or model/client trial was made for this addition.

## Published contracts

Official capability pages were checked on 2026-12-29:

| Operation | Public HTTP route | Input boundary |
| --- | --- | --- |
| [social.kuaishou.video.search](https://docs.kleardata.ai/capabilities/native-http%3Asocial.kuaishou.video.search) | POST /v1/native/social/kuaishou/videos/search | keyword, up to 100 Unicode characters |
| [social.kuaishou.video.detail.v2](https://docs.kleardata.ai/capabilities/native-http%3Asocial.kuaishou.video.detail.v2) | POST /v2/native/social/kuaishou/videos/detail | exact photo_id string or eID |
| [social.wechat_channels.video.search](https://docs.kleardata.ai/capabilities/native-http%3Asocial.wechat_channels.video.search) | POST /v1/native/social/wechat-channels/videos/search | exact finder username and keyword |
| [social.wechat_channels.video.detail](https://docs.kleardata.ai/capabilities/native-http%3Asocial.wechat_channels.video.detail) | POST /v1/native/social/wechat-channels/videos/detail | object_id, export_id or share_url; optional nonce/raw mode |

All four have Python, Node.js, cURL and English/Chinese guides. They reuse the
existing request boundary in examples/_shared/ and retain the published method,
operation identity, response text and full continuation input. Existing Xiaohongshu
and Douyin entrypoints remain in place. No dependency or workflow change is needed.

## Identity and workflow controls

Kuaishou uses search v1 and detail v2 explicitly. Numeric photo IDs can exceed
JavaScript safe integers; the API clients retain the original text, and the Node.js
local selection example rejects unsafe numbers rather than purchasing a rounded ID.
The Python selection uses exact integer-to-string conversion. Synthetic small IDs
allow both previews to print the same request; no real IDs are committed.

WeChat Channels search is within a specified finder username, not global search.
The fixture reproduces the minimal published parsed shape with only doc_id/title.
It deliberately **does not** supply a detail reference. Both selection examples
stop with detail_ready=false. A doc_id is never relabeled as object_id. Conditional
objectId/exportId selection only applies if the actual result supplies those
fields; they are not promised to exist. Detail can also use a known valid share
link. Export references may expire and raw mode may change the business layout.

The detail client requires a usable reference and checks numeric-string IDs,
matching nonce type, export prefix, share-link shape and JSON-boolean raw mode.
These input checks are not full business-data verification. The resolved video
identity must still be confirmed before interpretation.

Example caps: Kuaishou search 24 Credits/detail 8, at most 32 for two requests;
Channels search/detail 8 each, at most 16. These are caps, not prices or purchase
approval. A missing reference stops the Channels flow before a second purchase.
Valid empty pages can be charged. No automatic retry, redirect, polling,
pagination, account lookup, media download, playback or transcription is added.

## Verification boundary

Both language suites exercise real recipe entrypoints with synthetic HTTP.
The shared JSON input cases keep Python/Node.js validation aligned. Transport
checks cover rejection, pending/unknown outcomes, wrong operation, invalid JSON,
budget overflow and complete unknown-field preservation. A valid metadata envelope
does not prove all business fields, full coverage, identity, public-opinion trends,
user intent or sales. Live data checks require a separately bounded execution.

## 中文结论

新增快手搜索 v1/详情 v2、视频号号内搜索 v1/详情 v1，各提供多语言与中英文示例。
快手精确保留作品 ID，视频号明确 finder 范围和 doc_id 与作品引用的区别。
本次仅合成离线验证，不将测试或 CI 成功写成真实生产取数成功。

## Executed checks

Local runs used Python 3.12.12 and Node.js 22.22.3:

```sh
uv run --frozen python -m pytest -q
uv run --frozen ruff check .
uv run --frozen ruff format --check examples tests scripts
npm test
uv run --frozen python scripts/check_docs.py
git diff --check
```

Python **260 passed**, including **94** new public-contract/input/workflow cases.
Node.js **179 passed**, including **93** new contract/input cases. None were skipped.
Both suites used the same **43** input boundary cases. Ruff lint/format and the
checker for **102** tracked Markdown/JSON files passed. Four new Node.js help
commands worked without credentials.

The actual Python/Node.js selection commands in both English and Chinese guides
passed **24** local controls. Kuaishou's normal synthetic ID remained exact; for a
large numeric ID Python converted it losslessly and Node.js stopped. Channels
selection stopped on doc_id-only or unsafe numeric references and prepared the
correct body for exact objectId/exportId strings. All **496** local Markdown
targets and **162** shell blocks, including this check block, were validated.
Generated request/result filenames were confirmed ignored by Git. Privacy scans
found no private connection data or real API credentials. These checks executed
no remote API purchase or media retrieval.
