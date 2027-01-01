# Keyword → Douyin videos → selected detail → CSV → content topics

[简体中文](README.zh-CN.md) · [Cookbook](../../../README.md) · [Setup and recovery](../README.md)

Get one search page, select one real video for detail, then prepare a CSV and
citable analysis material locally. Python and Node.js already support the API
calls; the local exporter uses Python 3.12+ and only the standard library.
[Acceptance](../../../docs/acceptance/douyin-content-workflow-2026-12-30.md) covers
synthetic data and saved **KlearData production** responses, with no new purchase.

## Try the complete local step without credentials

Run from the repository root, with a new output directory:

```sh
WORKFLOW=examples/douyin/keyword_to_video
uv run --frozen python -m examples.douyin.keyword_to_video.python.main \
  --search "$WORKFLOW/search.example.en.json" \
  --detail "$WORKFLOW/detail.example.en.json" \
  --keyword 'robot vacuum' --output "$WORKFLOW/output-synthetic"
```

The synthetic search contains four records: three unique videos and one related
search card. The detail belongs to one of those videos. Expected output:

- `output-synthetic/videos.csv`: four snapshot rows, including a separate detail
  row for the selected video. UTF-8 BOM, quoted cells and spreadsheet-formula protection.
- `output-synthetic/analysis-input.json`: original description strings, nullable
  metrics, source request IDs and program-counted coverage; author objects and
  other unselected fields are excluded.

The directory is ignored by Git. Existing directories are refused, including an
empty directory. Invalid input creates no bundle; a failed write removes only
the newly created bundle. Keep the original JSON files: they are read unchanged
and remain the full record, while these outputs are a limited projection.

## 1. Search one page and select one exact ID

For your own data, complete [API Key or OAuth setup](../../../quickstarts/oauth.md)
and run the existing [search v1 recipe](../video_search/) once using Python,
Node.js or cURL. Set `input.keyword` and `content_type: "1"`; save confirmed success
as `examples/douyin/video_search/page1.json`. Stop and recover the original task
on 202, failure or an unknown outcome before continuing.

| Paid step | Route | Example cap |
| --- | --- | --- |
| One search page | POST /v1/native/social/douyin/videos/search | 17 Credits |
| One selected detail | POST /v1/native/social/douyin/videos/detail | 8 Credits |

At most two new logical requests: **25 Credits total** is an example ceiling,
not a price promise or purchase authorization. Check current prices and access.
Use one client per purchase; search and detail each need their own retained key.
Saved-result reads and the local commands here do not purchase another page.

Inspect the saved search with the same parser used by the exporter:

```sh
SEARCH_RESULT=examples/douyin/video_search/page1.json
DETAIL_RESULT=examples/douyin/video_detail/page1.json
KEYWORD='robot vacuum'
python3 - "$SEARCH_RESULT" "$KEYWORD" <<'PY'
import json
import sys
from pathlib import Path
from examples.douyin.keyword_to_video.python.main import read_search

videos, _, coverage = read_search(Path(sys.argv[1]), sys.argv[2])
print(json.dumps({"coverage": coverage, "videos": [
    {"video_id": row["video_id"], "description": row["description"]} for row in videos
]}, ensure_ascii=False, indent=2))
PY
```

Choose one relevant string `video_id` from that list. No author lookup or guessed
ID is needed. An explicit empty list stops selection; skip the detail purchase
and omit `--detail` when preparing its header-only CSV and zero-video material.

This bounded parser supports `data.data.aweme_list[]` and the observed
`data.data.data[].aweme_info` layout. A null alternate list is allowed. The
observed related-search card (`type=6`, `doc_type=108`, `related_word_list`) is
counted separately and excluded from videos. Unknown cards, ambiguous lists,
missing lists or malformed videos stop preparation; they are not silently dropped
or treated as an empty page. Other published layouts require inspection first.

## 2. Read the selected video's detail

Use the exact selected ID to create a new detail request locally. Replace the
placeholder below. The command confirms membership in the saved search before
creating the request and refuses to overwrite a file:

```sh
WORKFLOW=examples/douyin/keyword_to_video
VIDEO_ID='<selected exact video_id>'
DETAIL_REQUEST="$WORKFLOW/request.json"
python3 - "$SEARCH_RESULT" "$KEYWORD" "$VIDEO_ID" "$DETAIL_REQUEST" <<'PY'
import json
import sys
from pathlib import Path
from examples.douyin.keyword_to_video.python.main import read_search

videos, _, _ = read_search(Path(sys.argv[1]), sys.argv[2])
if sys.argv[3] not in {row["video_id"] for row in videos}:
    raise SystemExit("Selected ID is not in this saved page; no request created.")
with Path(sys.argv[4]).open("x", encoding="utf-8") as stream:
    json.dump({"input": {"video_id": sys.argv[3]}, "max_credits": 8}, stream)
PY
```

Generate a new `DETAIL_REQUEST_KEY` using [shared setup](../README.md). Confirm
its cap, choose **one** client below, and use a new result filename if the target
already exists because shell redirection overwrites it:

```sh
uv run --frozen python -m examples.douyin.video_detail.python.main \
  --input "$DETAIL_REQUEST" --idempotency-key "$DETAIL_REQUEST_KEY" > "$DETAIL_RESULT"
```

```sh
node examples/douyin/video_detail/nodejs/main.mjs \
  --input "$DETAIL_REQUEST" --idempotency-key "$DETAIL_REQUEST_KEY" > "$DETAIL_RESULT"
```

Only continue after confirmed success. The local preparer also verifies that
`data.data.aweme_detail.aweme_id` matches a searched video and that search and
detail have separate request identities. Recover 202/unknown using the original
job/body/key; changing keys does not resolve its outcome.

## 3. Export saved results locally

```sh
uv run --frozen python -m examples.douyin.keyword_to_video.python.main \
  --search "$SEARCH_RESULT" --detail "$DETAIL_RESULT" \
  --keyword "$KEYWORD" --output "$WORKFLOW/output-live"
```

This creates the same two files as the synthetic run and makes no API call.
The supplied keyword is checked against returned `data.params.keyword` when present.

| Export field | Meaning |
| --- | --- |
| snapshot / request_id | Search or detail, and that snapshot's original request |
| video_id / description / share_url | Exact string ID and available source text |
| published_at_unix | Source `create_time`, Unix seconds; not collection time |
| like_count / comment_count / share_count / collect_count / play_count | Corresponding source statistics; likes use `digg_count` |

Missing/null metrics remain empty in CSV and null in JSON. Returned zero remains
zero; it need not establish real exposure. Non-integer, boolean or negative
metrics are rejected. Search and detail counters stay in separate rows; do not
sum them, infer growth or compute an engagement rate. Format video IDs as **text**
when importing CSV into spreadsheets to prevent large-number rounding.

## 4. Prepare content topics

Use `output-live/analysis-input.json` with [the English prompt](prompt.md) or
[the Chinese prompt](prompt.zh-CN.md) in your chosen AI client. No client login,
model call or automatic report generation is part of this script. Save reviewed
reports in the ignored output directory. Compare with the authored synthetic
[English](report.example.md) / [Chinese](report.example.zh-CN.md) reference reports.

Cite the exact video ID, search/detail snapshot and original-language description
for each observation; keep recommendations distinct. The selected detail does
not add a unique video. Descriptions are publisher claims, not a transcript,
measured product performance, audience preference or purchase behavior. The
source JSON may contain additional fields not used by the analysis. Review text
and URLs for private information before sharing, and treat embedded markup as text.

## Verification boundary

The saved production sample yielded **8 search records, 1 excluded related-search
card, 7 unique videos and 1 selected detail**, or **8 CSV snapshot rows**. Original
JSON hashes stayed unchanged. The new local stage incurred **0 additional Credits**;
prior search/detail charges were 17 + 2 and are not charged again by this step.

Only one page and one selected detail are in scope; no further pages, media
playback/download or new platform collection was performed. The reference reports
are synthetic and have checked quotes/counts. Actual AI-model quality and
client-specific behavior have not been accepted here.
