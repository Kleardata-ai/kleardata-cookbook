# From a keyword to one note's comments and a CSV

[简体中文](README.zh-CN.md) · [Cookbook](../../../README.md)

Find a note, read its context, and export one page of comments. This is a bounded,
manual workflow built from three runnable API recipes and one local transformation.

**Live verified in KlearData production on 2026-12-28:** all three operations,
cross-language same-key replay, saved-result reads, and a 15-row real CSV export.
See the [acceptance receipt](../../../docs/acceptance/xiaohongshu-2026-12-28.md).
Committed fixtures contain no real notes, authors or comments.

## Versions

| Step | HTTP path | Expected meta.api_name |
| --- | --- | --- |
| Search v2 | `/v2/native/social/xhs/notes/search` | `social.xhs.note.search.v2` |
| Detail v2 | `/v2/native/social/xhs/notes/detail` | `social.xhs.note.detail.v2` |
| Comments v1 | `/v1/native/social/xhs/notes/comments` | `social.xhs.note.comments` |

v1 and v2 are independent contracts. Share the selected note ID, not cursors or
idempotency keys, between operations. A failed v1 attempt does not establish v2 availability.

## Scope and budget

- One keyword and one search page.
- Manually select **one** note with a valid ID.
- One detail request and one top-level comments page for that same ID.
- At most three new logical requests, each capped at 8 Credits: **24 Credits total**
  is this example's maximum budget, not an advertised price.
- CSV conversion is local and makes no API call. No replies, automatic pagination,
  retry or additional-note loop is included.

Check current prices and account access before authorizing real requests. The guide
does not itself authorize spending. Stop at a pending, failed or unconfirmed step;
recover its original identity before continuing. Do not create replacement keys to
get around the scope or budget.

## 1. Search one page

Complete [shared setup](../README.md), then run [note search](../note_search/)
from the repository root using Python, Node.js, or cURL. Edit its query and retain
the request file, key, and full result as `examples/xiaohongshu/note_search/page1.json`.
The v2 search example omits optional filters; use only the values published for v2.

Only after a confirmed HTTP 200, inspect `data.data.items[]`. Select one item with
`model_type=note` and a nonempty `note.id`. A valid empty result ends this workflow.
Do not mistake an ad/non-note item or a missing identifier for a usable note.

## 2. Read that note's detail

Open [note detail](../note_detail/). Put the selected ID into its `input.note_id`,
confirm that request's budget, generate a distinct key, and run one client.
Save the result as `examples/xiaohongshu/note_detail/page1.json` and verify the ID.
The checked example uses `data.data[].note_list[]`; preserve its full text and fields.

## 3. Read one comments page

Use [note comments](../note_comments/) with the **same selected note ID**, its own
budget and another distinct key. Save the confirmed result as
`examples/xiaohongshu/note_comments/page1.json`. A valid empty comments array is a
successful page; missing or unavailable data is a different outcome. Do not fetch
comment replies or follow `meta.next_input` within this three-request workflow.

Each step has a separate original key. Reuse a step's original key only when
recovering that exact step; do not reuse the search key for detail or comments.
Saved-result GET reads do not advance to another page or purchase another result.

## 4. Convert the saved page locally

From the repository root, using a new output filename:

```sh
uv run --frozen python -m examples.xiaohongshu.comments_to_csv.python.main \
  --input examples/xiaohongshu/note_comments/page1.json \
  --output examples/xiaohongshu/comments_to_csv/comments.csv
```

See [CSV field mapping and spreadsheet handling](../comments_to_csv/).
The original JSON stays unchanged. CSV contains selected fields only and is not
an archive of all business fields or all comments on the note.

## Try the local last step without a key

This command uses only the committed synthetic comments fixture, with no HTTP:

```sh
python3 -m examples.xiaohongshu.comments_to_csv.python.main \
  --input examples/xiaohongshu/note_comments/response.example.json \
  --output examples/xiaohongshu/comments_to_csv/comments-synthetic.csv
```

It exports one synthetic row. The exporter refuses an existing output filename.
For real acceptance, record service/environment, date, caller version, safe request
IDs, and observed outcomes. Keep real payloads and credentials out of the repository.

## Analyze the saved page

Continue with [comments to insights](../comments_to_insights/) to prepare a local
analysis input and write an evidence-linked user-needs/content report. It reuses
your saved data and states its single-page coverage.
