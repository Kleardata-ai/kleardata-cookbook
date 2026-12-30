# Search within one WeChat Channel

[简体中文](README.zh-CN.md) · [Platform guide](../README.md) · [Shared setup/recovery](../../README.md)

Latest: [2026-12-30 KlearData production acceptance](../../../docs/acceptance/social-oauth-live-2026-12-30.md).

**Offline tested; live retrieval pending.** All committed IDs, text and counts are synthetic.
[Verification scope](../../../docs/acceptance/kuaishou-channels-offline-2026-12-29.md).

`POST /v1/native/social/wechat-channels/videos/search` · `social.wechat_channels.video.search` · [API reference](https://docs.kleardata.ai/capabilities/native-http%3Asocial.wechat_channels.video.search)
Contract checked on 2026-12-29.

## Input and expected result

This is **search within a specified Channel**, not global WeChat search.
Supply both `username` (the exact `v2_<hex>@finder` identifier, at most 256
characters) and a nonblank `keyword` of up to 100 Unicode characters. A nickname
or account homepage URL cannot replace the finder username. Use an already known
channel identifier; this recipe does not perform account discovery.

The fixture uses `raw: false` and illustrates `data.data.items[]`, `doc_id`, `title`,
`username` and `keyword`. `raw: true` is a JSON boolean and can change layout;
retain the complete response rather than flattening it. **A `doc_id` is not an
`object_id` or `export_id`.** The published minimal example supplies only doc_id,
so it cannot on its own qualify a detail request.

For a separately budgeted continuation, copy the entire non-null `meta.next_input`,
including username, keyword, raw mode and opaque cursor. Null means no validated
next input, not complete channel history. No other page is fetched automatically.

## Run one request

Run from the repository root after [setup](../../README.md). Copy once, replace
all placeholders, confirm the request's cap, and generate a new REQUEST_KEY as
the setup guide describes. Choose **one** client for a logical purchase.
Use a new output filename when page1.json exists; shell redirection overwrites it.

```sh
RECIPE=examples/wechat_channels/video_search
cp -n "$RECIPE/request.example.json" "$RECIPE/request.json"
```

Python 3.12+:

```sh
uv run --frozen python -m examples.wechat_channels.video_search.python.main \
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
  --request POST "$KLEARDATA_BASE_URL/v1/native/social/wechat-channels/videos/search" \
  --header "Authorization: Bearer $KLEARDATA_API_KEY" \
  --header "Idempotency-Key: $REQUEST_KEY" \
  --header 'Content-Type: application/json' --data-binary @"$RECIPE/request.json" \
  --dump-header "$RECIPE/page1-curl.headers" --output "$RECIPE/page1-curl.json" \
  --write-out '%{stderr}HTTP %{http_code}\n'
```

The example cap is **17 Credits**, not a unit price or permission to spend. Check
current access/prices; valid empty pages can be charged. The clients send one
bounded POST, retain full data and do not retry, poll, paginate or switch versions.
Exit 0 verifies the expected operation, request identity and charge within cap,
not the completeness of the business data. Exit 1 is local rejection/API failure;
exit 2 is pending or unconfirmed. Follow [original-result recovery](../../README.md#pending-and-saved-results)
using the same body/key before another execution. Missing fields are not a reason
to purchase the same result again.
