# Get Xiaohongshu / RED note comments

[简体中文](README.zh-CN.md) · [Run and recover](../README.md) · [Complete workflow](../keyword_to_comments/)

**Python/Node.js live verified in KlearData production on 2026-12-28.**
See the [acceptance receipt](../../../docs/acceptance/xiaohongshu-2026-12-28.md).
Comment continuation was separately verified on 2026-12-29; see the page-2 steps below.
The JSON fixtures remain synthetic; they are not a complete business field list.

`POST /v1/native/social/xhs/notes/comments` · `social.xhs.note.comments` · [API reference](https://docs.kleardata.ai/capabilities/native-http%3Asocial.xhs.note.comments)

## Input and expected result

Replace `input.note_id` with the selected note ID. This request fetches one page
of top-level comments; replies are a separate capability and are not requested.
The synthetic response has `data.data.comments[]`, including optional content,
author, counts and timestamp fields. Additional fields and complete text are retained.
An empty comments array is valid; a missing or null array is not proof of zero comments.

After saving a confirmed result, use [comments to CSV](../comments_to_csv/) for
an entirely local export. It reads this explicit array without requesting another page.

## Run one request

Read [shared setup and recovery](../README.md) first. Run commands below from the **repository root**.

Copy the input file once, replace its required placeholder, and confirm its explicit budget. Keep an existing request and its original key during recovery.

```sh
RECIPE=examples/xiaohongshu/note_comments
cp -n "$RECIPE/request.example.json" "$RECIPE/request.json"
```

Generate `REQUEST_KEY` for a new request using the shared guide; choose **one** client. Keep the original value for recovery.

Python 3.12+:

```sh
uv run --frozen python -m examples.xiaohongshu.note_comments.python.main \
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
  --request POST "$KLEARDATA_BASE_URL/v1/native/social/xhs/notes/comments" \
  --header "Authorization: Bearer $KLEARDATA_API_KEY" \
  --header "Idempotency-Key: $REQUEST_KEY" \
  --header 'Content-Type: application/json' --data-binary @"$RECIPE/request.json" \
  --dump-header "$RECIPE/page1-curl.headers" --output "$RECIPE/page1-curl.json" \
  --write-out '%{stderr}HTTP %{http_code}\n'
```

## Continue exactly one more page

**Comments v1 page 2 live verified on 2026-12-29.** See the
[dated receipt](../../../docs/acceptance/xiaohongshu-comments-pagination-2026-12-29.md).
Each invocation still reads only one page. For this bounded exercise, choose at
most two new logical requests, each with an 8-Credit cap: **16 Credits total**.
Current prices govern; the live observation charged 5 Credits per successful page.

Continue only from a confirmed successful `page1.json`. If `meta.next_input` is
null, stop. Copy its **whole object**, preserving names, note identity, opaque
cursor and filters. Use the published POST/JSON contract above; do not rename
returned fields or construct input from `data.data.cursor` or `has_more` alone.
The checked second request retained the returned `sort: "default"` unchanged.

Choose **one** local preparation command. It makes no API call and refuses to
replace an existing `next-request.json`:

Python:

```sh
python3 - <<'PY'
import json
from pathlib import Path

page = json.loads(Path("examples/xiaohongshu/note_comments/page1.json").read_text())
meta = page.get("meta") if isinstance(page, dict) else None
following = meta.get("next_input") if isinstance(meta, dict) else None
if (not isinstance(meta, dict) or meta.get("api_name") != "social.xhs.note.comments"
        or "error" in page or not isinstance(following, dict) or not following):
    raise SystemExit("No validated comments next input; stopped.")
with Path("examples/xiaohongshu/note_comments/next-request.json").open("x") as output:
    json.dump({"input": following, "max_credits": 8}, output, ensure_ascii=False, indent=2)
    output.write("\n")
PY
```

Node.js:

```sh
node --input-type=module - <<'JS'
import { readFileSync, writeFileSync } from 'node:fs';

const page = JSON.parse(readFileSync('examples/xiaohongshu/note_comments/page1.json', 'utf8'));
const following = page?.meta?.next_input;
if (page?.error || page?.meta?.api_name !== 'social.xhs.note.comments'
    || !following || typeof following !== 'object' || Array.isArray(following)
    || Object.keys(following).length === 0) {
  throw new Error('No validated comments next input; stopped.');
}
writeFileSync('examples/xiaohongshu/note_comments/next-request.json',
  JSON.stringify({ input: following, max_credits: 8 }, null, 2) + '\n', { flag: 'wx' });
JS
```

Generate a distinct `NEXT_REQUEST_KEY` using the [shared setup](../README.md).
Choose one client below, keep that key/body for recovery, and use a new output
filename if `page2.json` already exists:

```sh
RECIPE=examples/xiaohongshu/note_comments
uv run --frozen python -m examples.xiaohongshu.note_comments.python.main \
  --input "$RECIPE/next-request.json" --idempotency-key "$NEXT_REQUEST_KEY" > "$RECIPE/page2.json"
```

```sh
RECIPE=examples/xiaohongshu/note_comments
node "$RECIPE/nodejs/main.mjs" \
  --input "$RECIPE/next-request.json" --idempotency-key "$NEXT_REQUEST_KEY" > "$RECIPE/page2.json"
```

A pending or unknown result stops this flow; recover its original task before
another execution. Do not treat an error or missing comments array as an empty
page. Do not submit both clients with different keys to test the same page.

After page 2 is confirmed, its CSV export is entirely local:

```sh
python3 -m examples.xiaohongshu.comments_to_csv.python.main \
  --input examples/xiaohongshu/note_comments/page2.json \
  --output examples/xiaohongshu/comments_to_csv/comments-page2.csv
```

The verified run returned 15 comments on each page, with 15 new IDs and no overlap
on page 2. Saved-result reads and cross-language same-key replays matched; the CSV
had 15 rows. Live ordering can shift between separate executions, so these counts
are an observation, not a page-size guarantee. Further pages and replies are
outside this two-page exercise.

## Budget, pagination and recovery

`max_credits: 8` is a request cap, not a unit-price promise. Each request/page has
its own budget; valid empty pages can be charged. Neither client automatically
retries, polls, follows redirects, paginates or switches services. Exit codes are
0 for a verified HTTP 200 envelope, 1 for rejection, and 2 for pending/unknown.
cURL has its own exit codes; HTTP 202 still needs a result read.

Use the [shared recovery guide](../README.md) for original-ID GET reads and
complete `meta.next_input` handling. A new page needs a new key and budget.
Keep the complete saved JSON; this recipe does not establish full platform coverage.
