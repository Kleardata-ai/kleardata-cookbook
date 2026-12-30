# From a keyword to one Kuaishou video's detail

[简体中文](README.zh-CN.md) · [Platform guide](../README.md) · [Setup](../../README.md)

Latest: [2026-12-30 KlearData production acceptance](../../../docs/acceptance/social-oauth-live-2026-12-30.md).

**Synthetic offline workflow; live retrieval pending.** Search one page, select
one exact work ID, then read that work using detail v2. This is at most two new
requests: search capped at 24 Credits, detail at 8, **32 Credits total** as an
example ceiling, not a quote or authorization. Retained results can be reused.

1. Run [search v1](../video_search/) and save the confirmed result. Inspect the
   actual works; the fixture uses data.data.mixFeeds[].feed.photo_id. An explicit
   empty array ends the workflow. Missing data or an unconfirmed result stops it.
2. Keep the exact numeric-string ID or eID. Python JSON integers are lossless;
   JavaScript must reject unsafe numeric IDs rather than String-convert rounded
   numbers. Prefer a supplied exact string/eID or losslessly parse the retained
   body. Do not substitute a user ID, URL or guessed ID.
3. Use the selected value as input.photo_id for [detail v2](../video_detail/), with
   a distinct key and budget. Match it against the returned work identity in
   data.data.photos[] when supplied. A mismatch stops interpretation. Keep full
   responses and each original request/key for recovery.

## Try selection without a key

These alternatives only print a request from the synthetic search fixture; they
make no HTTP call and create no file. The small numeric ID is illustrative.

Python:

```sh
python3 - <<'PY'
import json
from pathlib import Path

page = json.loads(Path("examples/kuaishou/video_search/response.example.json").read_text())
value = page["data"]["data"]["mixFeeds"][0]["feed"]["photo_id"]
if type(value) is int:
    value = str(value)
if not isinstance(value, str) or not value.strip():
    raise SystemExit("Exact photo ID unavailable; no detail request.")
print(json.dumps({"input": {"photo_id": value}, "max_credits": 8}, indent=2))
PY
```

Node.js:

```sh
node --input-type=module - <<'JS'
import { readFileSync } from 'node:fs';
const page = JSON.parse(readFileSync('examples/kuaishou/video_search/response.example.json', 'utf8'));
const value = page.data.data.mixFeeds[0].feed.photo_id;
if (!(typeof value === 'string' && value.trim()) && !Number.isSafeInteger(value)) {
  throw new Error('Exact photo ID unavailable; no detail request.');
}
console.log(JSON.stringify({ input: { photo_id: String(value) }, max_credits: 8 }, null, 2));
JS
```

Both print photo_id as the string `9000001` and an 8-Credit cap. The JavaScript
version intentionally fails for a numeric ID outside the safe-integer range.
The actual API clients retain complete response text, including large numeric
literals; later user code must still preserve exact identities.

No second search page or comment request is included. Metadata and counts do not
establish a transcript, purchase behavior or verified truth. On 202/unknown, use
[original-task recovery](../../README.md#pending-and-saved-results) before another
purchase. [Verification scope](../../../docs/acceptance/kuaishou-channels-offline-2026-12-29.md).
