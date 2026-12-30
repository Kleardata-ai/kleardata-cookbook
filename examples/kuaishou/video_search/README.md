# Search one page of Kuaishou videos

[简体中文](README.zh-CN.md) · [Platform guide](../README.md) · [Shared setup/recovery](../../README.md)

Latest: [2026-12-30 KlearData production acceptance](../../../docs/acceptance/social-oauth-live-2026-12-30.md).

**Offline tested; live retrieval pending.** All committed IDs, text and counts are synthetic.
[Verification scope](../../../docs/acceptance/kuaishou-channels-offline-2026-12-29.md).

`POST /v1/native/social/kuaishou/videos/search` · `social.kuaishou.video.search` · [API reference](https://docs.kleardata.ai/capabilities/native-http%3Asocial.kuaishou.video.search)
Contract checked on 2026-12-29.

## Input and expected result

Search one page with a nonblank `keyword` of up to 100 Unicode characters.
Optional filters are platform-specific strings: `sort_type` is `all`, `newest` or
`most_likes`; `publish_time` is `all`, `one_day`, `one_week` or `one_month`; `duration`
is `all`, `under_1_min`, `1_to_5_min` or `over_5_min`. This first-page example omits
them and the cursor. Do not copy Douyin's numeric-string filters.

The synthetic sample illustrates `data.data.mixFeeds[].feed`, with `photo_id` and
`caption`. Actual records can differ; inspect a relevant work and its identity.
An explicit empty array is a valid empty result; absent/null data is not zero works.
Follow only a complete non-null `meta.next_input` for a separately budgeted next
page; do not turn `pcursor` into a hand-built request.

**Keep IDs exact.** Numeric IDs may exceed JavaScript's safe-integer range.
The client prints the original response text; do not later round IDs with
`JSON.parse` and `String(number)`. Prefer a supplied exact string/eID, or use a
lossless parse of the retained JSON. Stop when the ID cannot be recovered exactly.

## Run one request

Run from the repository root after [setup](../../README.md). Copy once, replace
all placeholders, confirm the request's cap, and generate a new REQUEST_KEY as
the setup guide describes. Choose **one** client for a logical purchase.
Use a new output filename when page1.json exists; shell redirection overwrites it.

```sh
RECIPE=examples/kuaishou/video_search
cp -n "$RECIPE/request.example.json" "$RECIPE/request.json"
```

Python 3.12+:

```sh
uv run --frozen python -m examples.kuaishou.video_search.python.main \
  --input "$RECIPE/request.json" --idempotency-key "$REQUEST_KEY" > "$RECIPE/page1.json"
```

Node.js 22+:

```sh
node "$RECIPE/nodejs/main.mjs" \
  --input "$RECIPE/request.json" --idempotency-key "$REQUEST_KEY" > "$RECIPE/page1.json"
```

cURL 7.76+ alternative:

```sh
curl --silent --show-error --fail-with-body --max-time 130 \
  --request POST "$KLEARDATA_BASE_URL/v1/native/social/kuaishou/videos/search" \
  --header "Authorization: Bearer $KLEARDATA_API_KEY" \
  --header "Idempotency-Key: $REQUEST_KEY" \
  --header 'Content-Type: application/json' --data-binary @"$RECIPE/request.json" \
  --dump-header "$RECIPE/page1-curl.headers" --output "$RECIPE/page1-curl.json" \
  --write-out '%{stderr}HTTP %{http_code}\n'
```

The example cap is **24 Credits**, not a unit price or permission to spend. Check
current access/prices; valid empty pages can be charged. The clients send one
bounded POST, retain full data and do not retry, poll, paginate or switch versions.
Exit 0 verifies the expected operation, request identity and charge within cap,
not the completeness of the business data. Exit 1 is local rejection/API failure;
exit 2 is pending or unconfirmed. Follow [original-result recovery](../../README.md#pending-and-saved-results)
using the same body/key before another execution. Missing fields are not a reason
to purchase the same result again.
