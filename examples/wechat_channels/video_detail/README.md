# Read one WeChat Channels video detail

[简体中文](README.zh-CN.md) · [Platform guide](../README.md) · [Shared setup/recovery](../../README.md)

Latest: [2026-12-30 KlearData production acceptance](../../../docs/acceptance/social-oauth-live-2026-12-30.md).

**Offline tested; live retrieval pending.** All committed IDs, text and counts are synthetic.
[Verification scope](../../../docs/acceptance/kuaishou-channels-offline-2026-12-29.md).

`POST /v1/native/social/wechat-channels/videos/detail` · `social.wechat_channels.video.detail` · [API reference](https://docs.kleardata.ai/capabilities/native-http%3Asocial.wechat_channels.video.detail)
Contract checked on 2026-12-29.

## Input and expected result

Supply at least one documented reference: a numeric-string `object_id` (up to
32 digits), `export_id` beginning `export/` (up to 2048 characters), or a valid
`weixin.qq.com/sph/...` share link (up to 256 characters). Optional numeric-string
`object_nonce_id` belongs with its object ID and cannot identify a video alone.
The client validates these shapes before any request. It retains all supplied
fields; the API prioritizes object_id, then export_id, then share_url. Supply one
intended reference to avoid ambiguity. Export references expire; use a current one.

The copied request template uses object_id and `raw: false`. For another reference,
replace the object_id field in the JSON rather than leaving its placeholder beside
it. raw must be a JSON boolean. A raw response can have a different business layout.

The synthetic parsed response illustrates `data.data.id` and `title`. Match an
object ID when returned. Export/share resolution requires checking the actual
resolved identity; a transport success does not by itself prove the intended match.
No usable reference or a mismatched identity stops interpretation. A search doc_id
must never be relabeled as object_id. Preserve complete URL parameters and JSON.
This example saves metadata, not a video download, playback or transcript.

## Run one request

Run from the repository root after [setup](../../README.md). Copy once, replace
all placeholders, confirm the request's cap, and generate a new REQUEST_KEY as
the setup guide describes. Choose **one** client for a logical purchase.
Use a new output filename when page1.json exists; shell redirection overwrites it.

```sh
RECIPE=examples/wechat_channels/video_detail
cp -n "$RECIPE/request.example.json" "$RECIPE/request.json"
```

Python 3.12+:

```sh
uv run --frozen python -m examples.wechat_channels.video_detail.python.main \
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
  --request POST "$KLEARDATA_BASE_URL/v1/native/social/wechat-channels/videos/detail" \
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
