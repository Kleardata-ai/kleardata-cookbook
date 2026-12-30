# Search one page of Douyin videos

[简体中文](README.zh-CN.md) · [Setup and recovery](../README.md) · [Keyword workflow](../keyword_to_video/)

Latest: [2026-12-30 KlearData production acceptance](../../../docs/acceptance/social-oauth-live-2026-12-30.md).

**Live verified in KlearData production on 2026-12-30.** See the dated receipt
linked above. The original addition used offline tests only. All committed IDs, text, statistics and URLs are synthetic.
[Verification scope](../../../docs/acceptance/douyin-offline-2026-12-29.md).

`POST /v1/native/social/douyin/videos/search` · `social.douyin.video.search` · [API reference](https://docs.kleardata.ai/capabilities/native-http%3Asocial.douyin.video.search)
Contract checked on 2026-12-29.

## Input and expected result

Replace `input.keyword` with a nonblank keyword of at most 100 Unicode characters.
The example sets `content_type: "1"` for videos. Documented filter values are
strings: `sort_type` is `"0"` (general), `"1"` (likes) or `"2"` (latest);
`publish_time` is `"0"`, `"1"`, `"7"` or `"180"`. Other filters and defaults remain
in the official reference. Do not copy Xiaohongshu's `query`, filter values or
cursors into this operation.

The synthetic response illustrates `data.data.aweme_list[]`; other documented
representations include `items[].aweme_info` and `itemList[].AwemeInfo`.
Inspect the actual returned representation and its ID field instead of assuming
one exhaustive layout. Preserve all fields, embedded markup and URL parameters.
Treat strings as untrusted text; do not render `desc` as raw HTML.

An explicit empty list can be a legitimate result. A missing/null list does not
prove zero matches. This recipe sends one page only. If continuing separately,
copy the complete non-null `meta.next_input`, preserving keyword and filters;
do not synthesize a cursor from `offset`, `page`, `search_id` or `backtrace`.

## Run one request

Use Python 3.12+ or Node.js 22+, an API Key with access to this operation, and
[shared setup](../README.md). Run from the repository root. Copy the request once,
replace its required placeholder and confirm the explicit cap:

```sh
RECIPE=examples/douyin/video_search
cp -n "$RECIPE/request.example.json" "$RECIPE/request.json"
```

Generate `REQUEST_KEY` for a new logical request as the setup guide describes.
Choose **one** language client or cURL; do not purchase the same result per client.
If `page1.json` exists, choose another output name first because `>` overwrites it.

Python:

```sh
uv run --frozen python -m examples.douyin.video_search.python.main \
  --input "$RECIPE/request.json" --idempotency-key "$REQUEST_KEY" > "$RECIPE/page1.json"
```

Node.js:

```sh
node "$RECIPE/nodejs/main.mjs" \
  --input "$RECIPE/request.json" --idempotency-key "$REQUEST_KEY" > "$RECIPE/page1.json"
```

cURL 7.76+ alternative:

```sh
curl --silent --show-error --fail-with-body --max-time 130 \
  --request POST "$KLEARDATA_BASE_URL/v1/native/social/douyin/videos/search" \
  --header "Authorization: Bearer $KLEARDATA_API_KEY" \
  --header "Idempotency-Key: $REQUEST_KEY" \
  --header 'Content-Type: application/json' --data-binary @"$RECIPE/request.json" \
  --dump-header "$RECIPE/page1-curl.headers" --output "$RECIPE/page1-curl.json" \
  --write-out '%{stderr}HTTP %{http_code}\n'
```

## Budget and recovery

`max_credits: 17` is this request's cap, not a price promise or permission to spend.
Check current prices and access. Each successful request/page, including legitimate
empty pages, can be charged. The code sends one POST and retains the full response;
there is no automatic retry, polling, pagination, redirect or version switch.

Exit 0 verifies the expected HTTP-200 operation, request identity and charge within
budget, not all business fields. Exit 1 reports invalid configuration or rejection;
exit 2 is pending, unknown or unverifiable. For HTTP 202 or uncertainty, stop and
follow [original-result recovery](../README.md#pending-and-saved-results). Keep the
original input/key; missing fields do not justify buying the same result again.

## Local checks

```sh
uv run --frozen python -m pytest -q tests/test_douyin_recipes.py
node --test tests/douyin_recipes.test.mjs
```

Tests invoke the real recipe entrypoints using mocked HTTP. They do not verify
live retrieval, future availability, all pages or a specific AI client.
