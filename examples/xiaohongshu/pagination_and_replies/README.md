# Bounded pagination and comment replies

[简体中文](README.zh-CN.md) · [Cookbook](../../../README.md) · [Shared setup](../README.md)

**Partial live acceptance:** search page 2 passed; comments continuation and
reply retrieval remain blocked. See the [dated receipt](../../../docs/acceptance/xiaohongshu-pagination-replies-2026-12-28.md). This extends the accepted single-page workflow.
Use search v2, comments v1, and replies v1; detail v2 needs no pagination.
Each script sends one bounded page. The steps below are explicit user actions.

## Choose the next page

| Operation | Client directory | Required context |
| --- | --- | --- |
| Search v2 | `note_search/` | Original query and returned page/filter fields |
| Comments v1 | `note_comments/` | Same note ID and complete returned cursor input |
| Replies v1 | `comment_replies/` | Same note ID, parent comment ID and complete returned start input |

Read only a confirmed successful response. If `meta.next_input` is null, stop.
If it is an object, copy **all** its fields; raw `has_more` or source tokens alone
do not authorize a next page. Do not reuse cursors across versions or parents.
A repeated identical next input is not proof of progress: stop rather than loop.

From the repository root, select the previous page and a new request filename:

```sh
PREVIOUS_PAGE=examples/xiaohongshu/note_search/page1.json
NEXT_REQUEST=examples/xiaohongshu/note_search/next-request.json
```

Choose the copy command for your runtime. Both refuse null/invalid next input
and an existing output file. They create a request file without making an API call.

Python:

```sh
python3 - "$PREVIOUS_PAGE" "$NEXT_REQUEST" <<'PY'
import json
import sys
from pathlib import Path
payload = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
following = payload.get("meta", {}).get("next_input")
if not isinstance(following, dict) or not following:
    raise SystemExit("No validated next page; no request file created.")
with Path(sys.argv[2]).open("x", encoding="utf-8") as output:
    json.dump({"input": following, "max_credits": 8}, output, ensure_ascii=False, indent=2)
PY
```

Node.js:

```sh
node --input-type=module - "$PREVIOUS_PAGE" "$NEXT_REQUEST" <<'JS'
import { readFile, writeFile } from 'node:fs/promises';
const payload = JSON.parse(await readFile(process.argv[2], 'utf8'));
const following = payload.meta?.next_input;
if (!following || typeof following !== 'object' || Array.isArray(following) || !Object.keys(following).length) {
  console.error('No validated next page; no request file created.');
  process.exit(2);
}
await writeFile(process.argv[3], JSON.stringify({ input: following, max_credits: 8 }, null, 2), { encoding: 'utf8', flag: 'wx' });
JS
```

## Submit exactly one new page

Check the copied context and explicit cap, generate a **new** key, and call the
matching recipe with `--input "$NEXT_REQUEST"`. Save its response under a new name
such as `page2.json`. Never submit both language clients as two new requests;
keep the original key when recovering or replaying that page.

Choose a finite page count and total budget before starting. For this acceptance,
the additional scope is search page 2, comments page 2, one reply thread, and a
second reply page only when provided: at most four new requests with an 8-Credit
cap each, at most 32 Credits. This is a test ceiling, not a price promise.
Valid empty pages can be charged. Stop at pending, failed or unknown outcomes and
follow the [original-result recovery instructions](../README.md).

## Read replies separately

After a confirmed comments page, choose one parent with reported replies and follow
[the v1 reply recipe](../comment_replies/). Preserve both IDs on every reply page.
If the server provides no next reply input, stop; do not invent start values just
to force another page.

Save each comments page independently. The [CSV exporter](../comments_to_csv/)
can export each top-level comments page to its own file; it rejects reply envelopes.
Retain the original JSON, compare IDs when checking overlap, and do not silently
remove records. Live ranking and comment updates can change page boundaries, so a
bounded sample is not a complete or immutable platform snapshot.
