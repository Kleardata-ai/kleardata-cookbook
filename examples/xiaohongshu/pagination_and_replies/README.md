# Bounded pagination

[简体中文](README.zh-CN.md) · [Cookbook](../../../README.md) · [Shared setup](../README.md)

Reply update: [2026-12-30 production recheck](../../../docs/acceptance/social-oauth-live-2026-12-30.md) still failed, with no charge; no second page was requested.

**Comments v1 verified through page 3 on 2026-12-29.** See the
[third-page receipt](../../../docs/acceptance/xiaohongshu-comments-page3-2026-12-29.md).
Search v2 page 2 was previously checked in the [historical receipt](../../../docs/acceptance/xiaohongshu-pagination-replies-2026-12-28.md).
Use search v2 and comments v1; detail v2 needs no pagination. Each client sends one
bounded POST. The following steps are explicit actions, not an automatic loop.

## Choose the next page

| Operation | Client directory | Context to preserve |
| --- | --- | --- |
| Search v2 | `note_search/` | Original query and complete returned page/filter input |
| Comments v1 | `note_comments/` | Same note ID and complete returned cursor/filter input |

Use only a confirmed successful response. Stop if `meta.next_input` is null.
Otherwise copy **every field**, preserving its type and value. Raw `has_more` or a
business cursor alone does not qualify a next request. Do not reuse inputs across
versions or notes. A repeated input is not proof of progress; stop rather than loop.

The default example continues a saved comments page 2 to page 3. For another
operation, select that operation's saved page and a new local request filename:

```sh
PREVIOUS_PAGE=examples/xiaohongshu/note_comments/page2.json
NEXT_REQUEST=examples/xiaohongshu/note_comments/page3-request.json
```

Choose one copy command. Both make no HTTP request and refuse invalid/null next
input or an existing output. They preserve the full returned object.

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

## Submit one new page

Check the copied context and explicit cap. Generate a new `NEXT_REQUEST_KEY` using
[shared setup](../README.md), then choose one matching client. Keep this page's
original key/body for recovery. Choose a new output filename if `page3.json` exists.

```sh
uv run --frozen python -m examples.xiaohongshu.note_comments.python.main \
  --input "$NEXT_REQUEST" --idempotency-key "$NEXT_REQUEST_KEY" \
  > examples/xiaohongshu/note_comments/page3.json
```

```sh
node examples/xiaohongshu/note_comments/nodejs/main.mjs \
  --input "$NEXT_REQUEST" --idempotency-key "$NEXT_REQUEST_KEY" \
  > examples/xiaohongshu/note_comments/page3.json
```

For a fresh three-page comments run, choose at most three logical requests, each
capped at 8 Credits: **24 Credits total** is an example ceiling, not a unit price
or purchase authorization. If pages are already retained, purchase only the
requested continuation; rereading saved results does not fetch earlier pages again.
Do not buy the same page once per language. Valid empty pages can be charged.

Stop on pending, failed or unknown outcomes and follow [original-task recovery](../README.md).
Do not create replacement keys just to bypass a failure. For an old cursor rejected
with 422, the API reference describes rereading the saved result to refresh its
supported next input without repurchasing the earlier page.

## Save and check the result

Confirm the page's operation and identity, compare comment IDs for new records and
overlap, and retain full JSON. Export a confirmed top-level-comments page locally:

```sh
python3 -m examples.xiaohongshu.comments_to_csv.python.main \
  --input examples/xiaohongshu/note_comments/page3.json \
  --output examples/xiaohongshu/comments_to_csv/comments-page3.csv
```

The live third page returned 15 new IDs, no overlap with the 30 retained IDs from
pages 1–2, and a 15-row CSV. Saved reads and cross-language same-key replay matched.
A further next input was not followed. Page sizes and ranking may change between
executions; this does not qualify complete platform collection.

Replies are a separate capability and remain outside this verified comments/search
workflow. No successful reply retrieval or reply pagination is claimed here.
