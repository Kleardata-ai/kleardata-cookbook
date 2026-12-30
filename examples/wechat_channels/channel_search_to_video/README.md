# Search a specified Channel, then inspect a valid video reference

[简体中文](README.zh-CN.md) · [Platform guide](../README.md) · [Setup](../../README.md)

Latest: [2026-12-30 KlearData production acceptance](../../../docs/acceptance/social-oauth-live-2026-12-30.md).

**Offline controls only; live retrieval pending.** Start from a known finder
username and search keyword, not global WeChat search. Read
[one in-channel search page](../video_search/). Preserve its full returned data,
selected record and provenance; raw mode can change the layout.

## A search document ID is not a video reference

The published minimal search response, reproduced synthetically here, has only
`doc_id` and title in each item. **That result must stop before detail.** Do not
rename doc_id to object_id, infer an identity from a title, or buy an additional
lookup to conceal the missing reference.

If the actual selected result supplies a numeric-string objectId or current
exportId, the [detail recipe](../video_detail/) accepts the corresponding
object_id/export_id input. A user-supplied legitimate share link for that same
selected work is another documented reference. Keep identities exact and ensure
the result really refers to the intended video. Export references can expire.
These conditional reference fields are not promised to exist in every search row.

Only after a usable reference is confirmed, send detail with a new key and its
own cap, preserving an optional matching nonce where supplied. Verify its resolved
identity; no usable or mismatched identity stops interpretation. Default raw=false
and raw=true can return different layouts.

## Try the missing-reference stop without a key

Each local command inspects the synthetic parsed search shape and prints a result.
It makes no HTTP call or file. These are selection controls, not a universal parser
for raw responses or arbitrary result layouts.

Python:

```sh
python3 - <<'PY'
import json
import re
from pathlib import Path

page = json.loads(Path("examples/wechat_channels/video_search/response.example.json").read_text())
item = page["data"]["data"]["items"][0]
object_id, export_id = item.get("objectId"), item.get("exportId")
if isinstance(object_id, str) and re.fullmatch(r"[0-9]{1,32}", object_id):
    result = {"input": {"object_id": object_id}, "max_credits": 17}
elif isinstance(export_id, str) and export_id.startswith("export/") and len(export_id) > 7:
    result = {"input": {"export_id": export_id}, "max_credits": 17}
else:
    result = {"detail_ready": False, "reason": "No documented detail reference; doc_id is insufficient."}
print(json.dumps(result, indent=2))
PY
```

Node.js:

```sh
node --input-type=module - <<'JS'
import { readFileSync } from 'node:fs';
const page = JSON.parse(readFileSync('examples/wechat_channels/video_search/response.example.json', 'utf8'));
const item = page.data.data.items[0];
let result;
if (typeof item.objectId === 'string' && /^[0-9]{1,32}$/.test(item.objectId)) {
  result = { input: { object_id: item.objectId }, max_credits: 17 };
} else if (typeof item.exportId === 'string' && item.exportId.startsWith('export/') && item.exportId.length > 7) {
  result = { input: { export_id: item.exportId }, max_credits: 17 };
} else {
  result = { detail_ready: false, reason: 'No documented detail reference; doc_id is insufficient.' };
}
console.log(JSON.stringify(result, null, 2));
JS
```

Both print detail_ready=false: the fixture has a doc_id, with no usable detail
reference. Do not purchase detail using that synthetic ID. A detail can be run
independently when you already have its documented reference.

Search and a conditionally valid detail each have an 17-Credit example cap:
**at most 34 Credits**, not a quote or authorization. With no reference, the flow
stops after one search. Keep each operation's body/key, use
[original-result recovery](../../README.md#pending-and-saved-results) on uncertainty,
and add no extra page, account lookup, media download or transcription here.
[Verification scope](../../../docs/acceptance/kuaishou-channels-offline-2026-12-29.md).
