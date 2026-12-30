# Douyin recipes: setup and recovery

[简体中文](README.zh-CN.md) · [Cookbook](../../README.md) · [Keyword → video](keyword_to_video/)

Latest: [2026-12-30 KlearData production acceptance](../../docs/acceptance/social-oauth-live-2026-12-30.md).

These recipes use the published **Douyin video search v1 and video detail v1**
contracts. They do not use TikTok or Xiaohongshu endpoints/parameters. Python 3.12+
(httpx) and Node.js 22+ (native fetch) share the repository's existing request logic
in `examples/_shared/`; download the whole repository and run from its root.

```sh
uv sync --frozen
export KLEARDATA_BASE_URL='https://api.kleardata.ai'
export KLEARDATA_API_KEY='<your KlearData API key>'
```

This explicitly selects **KlearData production**. Credentials for another service
must not be silently substituted. Keep keys and actual data out of Git.

Python / Node.js also support OAuth: [comparison and complete authorization code](../../quickstarts/oauth.md). cURL examples use an API key.

## One logical request, one saved key

Generate and retain a key only for a new request. Choose one runtime:

```sh
REQUEST_KEY="$(python3 -c 'import uuid; print(uuid.uuid4())')"
```

```sh
REQUEST_KEY="$(node --input-type=module -e 'import { randomUUID } from "node:crypto"; console.log(randomUUID())')"
```

Use one client per purchase. Keep the same body/key for replay. A changed operation,
page or input needs a new key and explicit budget; do not rotate keys to bypass
an unknown outcome. Both clients print complete responses to stdout, diagnostics
to stderr, and use a 130-second request deadline without automatic retry or polling.

| Exit | Meaning |
| --- | --- |
| 0 | HTTP 200, expected operation/request identity and charge within cap |
| 1 | Local rejection or non-200/202 API response; inspect the returned instructions |
| 2 | Pending, unknown transport outcome, or unverifiable metadata |

The example caps are search 17 Credits and detail 8 Credits. They are not price
promises or authorization; current account access and prices apply. Valid empty
pages can be charged. A successful envelope does not verify every business field.

## Pending and saved results

On 202, retain the original `job_id`, `status_url` and waiting instructions. Read
the original result; do not start detail, buy another search, or silently switch
versions. Result reads use `GET /v1/native/results/{query_id}` for these operations.
For a successful display ID with the literal `kleardata-` prefix, remove exactly
that prefix before building the result URL; pending job_id is already the raw ID.

```sh
RESULT_ID='<original business request ID>'
RESULT_ID="${RESULT_ID#kleardata-}"
RESULT_PATH="$(python3 -c 'import sys; from urllib.parse import quote; print(quote(sys.argv[1], safe=""))' "$RESULT_ID")"
curl --silent --show-error --fail-with-body --max-time 30 \
  "$KLEARDATA_BASE_URL/v1/native/results/$RESULT_PATH" \
  --header "Authorization: Bearer $KLEARDATA_API_KEY" \
  --output examples/douyin/saved-result.json \
  --write-out '%{stderr}HTTP %{http_code}\n'
```

Choose a new output name when preserving earlier results; redirection/cURL output
can replace a local file. Saved reads do not purchase another page. A timeout is
not proof that no execution or charge happened. Follow the actual error code,
hint, next action and any returned waiting evidence. Terminal failures replay the
original outcome; do not automatically submit again with a new key.

For separately authorized pagination, copy the entire non-null `meta.next_input`
into the next request's input with a new key and budget. Preserve all keyword,
filter and cursor fields; do not reuse Xiaohongshu/TikTok continuations.
The default workflow stops after one search page and one selected detail.

The [complete keyword workflow](keyword_to_video/) also prepares a local snapshot CSV and content-topic material from saved results.

## Verification

[Offline verification](../../docs/acceptance/douyin-offline-2026-12-29.md) uses only
synthetic HTTP. The official [search](https://docs.kleardata.ai/capabilities/native-http%3Asocial.douyin.video.search),
[detail](https://docs.kleardata.ai/capabilities/native-http%3Asocial.douyin.video.detail)
and [calling](https://docs.kleardata.ai/api/calling) contracts were checked on
2026-12-29. No live retrieval, full-platform collection or AI-client connection is
established by the offline result.
