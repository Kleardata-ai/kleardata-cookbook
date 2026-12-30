# Read a Kuaishou video with v2

[简体中文](README.zh-CN.md) · [Platform guide](../README.md) · [Shared setup/recovery](../../README.md)

Latest: [2026-12-30 KlearData production acceptance](../../../docs/acceptance/social-oauth-live-2026-12-30.md).

**Offline tested; live retrieval pending.** All committed IDs, text and counts are synthetic.
[Verification scope](../../../docs/acceptance/kuaishou-channels-offline-2026-12-29.md).

`POST /v2/native/social/kuaishou/videos/detail` · `social.kuaishou.video.detail.v2` · [API reference](https://docs.kleardata.ai/capabilities/native-http%3Asocial.kuaishou.video.detail.v2)
Contract checked on 2026-12-29.

## Input and expected result

Use an exact numeric photo ID **as a string**, or an exact eID, in `photo_id`.
Do not use a profile ID or URL. This explicitly selects v2; a v1 response layout
or ID field must not be assumed compatible.

The synthetic v2 body illustrates `data.data.photos[]`. Match the requested numeric
ID or eID against the returned identity, such as `photo_id` or `originalPhotoId`,
and stop when the match is missing or ambiguous. The example's small integer ID
is synthetic; real IDs can exceed JavaScript's safe integer range. Preserve the
raw response and an exact string identifier before making a later request.

Fields and counts are optional observations, not a transcript, verified use or
sales. This recipe saves metadata; it does not download or play media.

## Run one request

Run from the repository root after [setup](../../README.md). Copy once, replace
all placeholders, confirm the request's cap, and generate a new REQUEST_KEY as
the setup guide describes. Choose **one** client for a logical purchase.
Use a new output filename when page1.json exists; shell redirection overwrites it.

```sh
RECIPE=examples/kuaishou/video_detail
cp -n "$RECIPE/request.example.json" "$RECIPE/request.json"
```

Python 3.12+:

```sh
uv run --frozen python -m examples.kuaishou.video_detail.python.main \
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
  --request POST "$KLEARDATA_BASE_URL/v2/native/social/kuaishou/videos/detail" \
  --header "Authorization: Bearer $KLEARDATA_API_KEY" \
  --header "Idempotency-Key: $REQUEST_KEY" \
  --header 'Content-Type: application/json' --data-binary @"$RECIPE/request.json" \
  --dump-header "$RECIPE/page1-curl.headers" --output "$RECIPE/page1-curl.json" \
  --write-out '%{stderr}HTTP %{http_code}\n'
```

The example cap is **8 Credits**, not a unit price or permission to spend. Check
current access/prices; valid empty pages can be charged. The clients send one
bounded POST, retain full data and do not retry, poll, paginate or switch versions.
Exit 0 verifies the expected operation, request identity and charge within cap,
not the completeness of the business data. Exit 1 is local rejection/API failure;
exit 2 is pending or unconfirmed. Follow [original-result recovery](../../README.md#pending-and-saved-results)
using the same body/key before another execution. Missing fields are not a reason
to purchase the same result again.
