# Export saved comments to CSV

[简体中文](README.zh-CN.md) · [Complete workflow](../keyword_to_comments/)

**Local recipe, offline tested.** Python 3.12+ standard library only; no credentials,
network, extra pages or Credits are needed. Input is one complete saved successful
`social.xhs.note.comments` envelope with an explicit `data.data.comments` array.
Run from the repository root.

```sh
python3 -m examples.xiaohongshu.comments_to_csv.python.main \
  --input examples/xiaohongshu/note_comments/response.example.json \
  --output examples/xiaohongshu/comments_to_csv/comments-synthetic.csv
```

## Fields

| CSV column | Saved JSON field |
| --- | --- |
| request_id | meta.request_id |
| note_id | comment.note_id |
| comment_id | comment.id |
| content | comment.content |
| author_name | comment.user.nickname |
| author_id | comment.user.userid |
| like_count | comment.like_count |
| reply_count | comment.sub_comment_count |
| timestamp | comment.time |

## Output and failures

The synthetic fixture exports one row. For real data, replace `--input` with your
confirmed saved page and choose a new output filename. Output is UTF-8 with BOM;
commas, quotes and multiline content use standard CSV quoting. Missing/null optional
fields become empty cells. Valid empty comments produce a header-only CSV.

A missing/null comments array, wrong operation, error envelope, invalid metadata,
or malformed row is rejected before creating output. An existing CSV is never
overwritten. Exit 0 reports the row count on stderr; exit 1 reports an observable
failure without echoing comment contents.

Untrusted string cells beginning with spreadsheet formula characters (`=`, `+`,
`-`, `@`), including after whitespace, or beginning with a tab/newline are prefixed
with an apostrophe. This is visible CSV escaping; the saved JSON is never modified.
Import identifier columns as text in your spreadsheet to preserve formatting.
The CSV is a selected-field view, not a replacement for the original result.

Use [comments to insights](../comments_to_insights/) to count and deduplicate this
saved CSV, prepare comment text/IDs, and produce a cited single-page analysis.
