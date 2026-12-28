# Search Xiaohongshu / RED notes by keyword

[简体中文](README.zh-CN.md) · [Run and recover](../README.md) · [Complete workflow](../keyword_to_comments/)

**Offline tested; live acceptance pending.** Public KlearData production contract checked on 2026-12-28. The JSON fixtures are synthetic.

`POST /v1/native/social/xhs/notes/search` · `social.xhs.note.search` · [API reference](https://docs.kleardata.ai/capabilities/native-http%3Asocial.xhs.note.search)

## Input and expected result

Replace `input.query` in the request file. The example explicitly sets page 1,
`sort_type=general`, and empty `note_type` / `note_time` for unrestricted filters.
Omitting the last two fields retains the documented regular-note / past-week defaults.
Use the exact published values; schema acceptance does not prove search recall or ranking quality.

The synthetic response has notes at `data.data.items[]`, with the identifier in
`item.note.id`. Items can have different model types, absent notes or null fields.
Choose one actual note record and its nonempty ID before requesting detail or comments.
A valid empty result ends this task without speculative follow-up calls.

## Run one request

Read [shared setup and recovery](../README.md) first. Run commands below from the **repository root**.

Copy the input file once, replace its required placeholder, and confirm its explicit budget. Keep an existing request and its original key during recovery.

```sh
RECIPE=examples/xiaohongshu/note_search
cp -n "$RECIPE/request.example.json" "$RECIPE/request.json"
```

Generate `REQUEST_KEY` for a new request using the shared guide; choose **one** client. Keep the original value for recovery.

Python 3.12+:

```sh
uv run --frozen python -m examples.xiaohongshu.note_search.python.main \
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
  --request POST "$KLEARDATA_BASE_URL/v1/native/social/xhs/notes/search" \
  --header "Authorization: Bearer $KLEARDATA_API_KEY" \
  --header "Idempotency-Key: $REQUEST_KEY" \
  --header 'Content-Type: application/json' --data-binary @"$RECIPE/request.json" \
  --dump-header "$RECIPE/page1-curl.headers" --output "$RECIPE/page1-curl.json" \
  --write-out '%{stderr}HTTP %{http_code}\n'
```

## Budget, pagination and recovery

`max_credits: 8` is a request cap, not a unit-price promise. Each request/page has
its own budget; valid empty pages can be charged. Neither client automatically
retries, polls, follows redirects, paginates or switches services. Exit codes are
0 for a verified HTTP 200 envelope, 1 for rejection, and 2 for pending/unknown.
cURL has its own exit codes; HTTP 202 still needs a result read.

Use the [shared recovery guide](../README.md) for original-ID GET reads and
complete `meta.next_input` handling. A new page needs a new key and budget.
Keep the complete saved JSON; this recipe does not establish full platform coverage.
