# Douyin API examples: offline verification — 2026-12-29

[Cookbook](../../README.md) · [Douyin setup](../../examples/douyin/) · [中文流程](../../examples/douyin/keyword_to_video/README.zh-CN.md)

**Offline tested; live retrieval pending.** These examples add public Douyin
video search and detail operations. No live or paid data request was made.
All committed video IDs, descriptions, counts and URLs are synthetic.

## Published contracts checked

The official [search reference](https://docs.kleardata.ai/capabilities/native-http%3Asocial.douyin.video.search)
and [detail reference](https://docs.kleardata.ai/capabilities/native-http%3Asocial.douyin.video.detail)
were read on 2026-12-29. Both use POST under `/v1/native/social/douyin/videos/`.
Search requires `input.keyword` (1–100 characters); the example sets string
`content_type: "1"`. Detail requires an exact `input.video_id` string with up to
64 permitted ID characters. Expected operation IDs are `social.douyin.video.search`
and `social.douyin.video.detail`. These are not TikTok or Xiaohongshu operations.

The task-based recipes and separate keyword-to-video workflow follow the runnable,
copyable-example organization of the [OpenAI Cookbook](https://github.com/openai/openai-cookbook)
and [Claude Cookbooks](https://github.com/anthropics/claude-cookbooks). The actual
request and response contracts remain the service's own official references.

## Implementation and acceptance scope

Python/httpx and Node.js/native fetch entrypoints share `examples/_shared/` with
the existing Xiaohongshu recipes. The three existing task paths stay stable; their
imports were updated to the shared location. Route/operation/input-field choices
are explicit; business data, unknown fields, URL parameters and complete next input
are preserved. Each client sends one request without automatic retry, pagination,
redirect-following or version switching. No new dependencies were added.

Search examples have a 16-Credit cap and detail an 8-Credit cap: 24 is the combined
example ceiling, not a price promise or permission to spend. The fixture charges
12 and 3 are synthetic illustrations, not live quotes. Search only returns one
page; detail does not download media, transcribe video or obtain comments.

The offline workflow invokes actual Python entrypoints, selects the video's
synthetic ID from search, sends that same ID to detail, and verifies two distinct
keys and the combined cap. The keyless README command prints a detail request from
a local synthetic fixture; it performs no HTTP call. Node.js independently checks
both operation entrypoints. CI uses mocks and needs no account credentials.

Business examples are illustrative optional fields, not complete schemas. Empty
search arrays, absent records and failed requests remain distinct. A successful
transport envelope does not establish full business coverage, truth of a post,
verified use, purchase behavior or sales. The examples stop after one search
page and one selected detail.

## 中文边界

本轮新增抖音视频搜索与详情的 Python、Node.js、cURL 及中英文流程。
仅合成 HTTP 离线验收，不新增付费请求，不将测试通过写成真实生产取数成功。
原小红书入口保持可用并执行回归测试。

## Executed checks

Local verification used Python 3.12.12 and Node.js 22.22.3:

```sh
uv run --frozen python -m pytest -q
uv run --frozen ruff check .
uv run --frozen ruff format --check examples tests scripts
npm test
uv run --frozen python scripts/check_docs.py
git diff --check
```

Python: **166 passed**, including **33** new Douyin request/limit/workflow cases.
Node.js: **86 passed**, including **30** new Douyin entrypoint cases. No test was
skipped. Ruff lint/format and validation of **74** tracked Markdown/JSON files
passed. Both language versions of the keyless README preview were actually run
and produced the same synthetic detail request without HTTP. Node.js help was
run for both new entrypoints. All **366** local Markdown targets and **113**
shell blocks (including this verification block) were checked separately.

The tests exercise exact route/operation identity, complete continuation input,
Unicode keyword limits, video-ID limits, empty search arrays, untouched nested
fields/URL signatures, malformed JSON, pending/rejected/redirected/unknown
outcomes, and prevention of retries. The existing Xiaohongshu tests ran against
the relocated shared request boundary. No live data was used for these checks.
