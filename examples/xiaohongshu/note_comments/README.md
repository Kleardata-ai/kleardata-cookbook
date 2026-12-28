# Xiaohongshu / RED note comments API

[简体中文](README.zh-CN.md) · [Cookbook](../../../README.md) · [API reference](https://docs.kleardata.ai/capabilities/native-http%3Asocial.xhs.note.comments)

Fetch one page of top-level comments from a Xiaohongshu (RED / 小红书) note with
Python, Node.js, or cURL. Replies to individual comments are a separate operation.

**Verification: offline tested; live acceptance pending.** The committed response
is synthetic. This candidate does not establish current API availability or
successful live replay and result retrieval.

| Item | Value |
| --- | --- |
| Endpoint | `POST /v1/native/social/xhs/notes/comments` |
| Operation | `social.xhs.note.comments` |
| Default service | `https://api.kleardata.ai` |
| Python | 3.12+, with `httpx>=0.28,<1` |
| Node.js | 22+, native `fetch`, no npm dependencies |
| Request scope | One page; no automatic retry or pagination |

## Prepare your request

Create an API key in the [KlearData Dashboard](https://dashboard.kleardata.ai/).
Check your account balance, key limits, and access to this operation. An entry in
the [public catalog](https://api.kleardata.ai/v1/public/capabilities?view=reference)
does not itself grant execution access.

From the repository root:

```sh
cd examples/xiaohongshu/note_comments
export KLEARDATA_BASE_URL='https://api.kleardata.ai'
export KLEARDATA_API_KEY='<your API key>'
cp request.example.json request.json
```

The environment variable names retain the existing `KLEARDATA_` convention. Credentials
must belong to the selected service. KlearData users may explicitly set
`KLEARDATA_BASE_URL=https://api.kleardata.ai` with their KlearData key. The script never
switches services or follows redirects.

Edit `request.json` and replace `REPLACE_WITH_YOUR_NOTE_ID` with a note ID you are
authorized to access. In a full note URL, it is usually the segment after
`/explore/` and before `?`. A short link is not a note ID.

`max_credits: 8` is an explicit **request budget**, not a quoted unit price. Check
the current price and your account's terms before executing. Successful pages,
including valid empty pages, are charged under the service contract.

For a new logical request, Python/cURL users can generate a key below; Node.js
users can use the native command in the Node.js section. Retain this key:

```sh
REQUEST_KEY="$(python3 -c 'import uuid; print(uuid.uuid4())')"
```

Keep the original input and key when recovering or replaying this request. A new
page or changed input is a new request with a new key and its own budget.

## Python

With [uv](https://docs.astral.sh/uv/), run from this recipe's directory:

```sh
uv run --no-project --with 'httpx>=0.28,<1' python python/main.py \
  --input request.json --idempotency-key "$REQUEST_KEY" > page1.json
```

If `httpx` is already installed, use `python3 python/main.py` with the same
arguments. The complete response goes to standard output; diagnostics go to
standard error. Each script sends one POST and waits at most 130 seconds.

| Exit | Meaning |
| --- | --- |
| `0` | HTTP 200 with matching operation, request identity, and a charge within the supplied budget |
| `1` | Invalid local input/configuration or a non-200/202 HTTP response; inspect the saved response |
| `2` | Pending job, unknown network outcome, or an unverifiable response; retain the original identity |

## Node.js

Node.js 22+ uses native `fetch` and needs no npm installation. From the same recipe
directory, generate a key only for a **new** request, then run the client.
For recovery or replay, skip key generation and reuse the original value.

```sh
REQUEST_KEY="$(node --input-type=module -e 'import { randomUUID } from "node:crypto"; console.log(randomUUID())')"
node nodejs/main.mjs --input request.json --idempotency-key "$REQUEST_KEY" > page1.json
```

Choose one client for a logical request. Node.js uses the same exit codes, budget,
130-second total deadline, and no-retry/no-redirect behavior as Python. Both versions
share the JSON fixtures and HTTP status cases; each has its own offline tests.

## cURL

Alternatively, use cURL 7.76+ for the same request. Choose one client; reuse the
same key and body if replaying the same logical request.

```sh
curl --silent --show-error --fail-with-body --max-time 130 \
  --request POST "$KLEARDATA_BASE_URL/v1/native/social/xhs/notes/comments" \
  --header "Authorization: Bearer $KLEARDATA_API_KEY" \
  --header "Idempotency-Key: $REQUEST_KEY" \
  --header 'Content-Type: application/json' \
  --data-binary @request.json \
  --dump-header page1-curl.headers --output page1-curl.json \
  --write-out '%{stderr}HTTP %{http_code}\n'
```

cURL uses its own exit codes. HTTP 202 still means that you need to read the
original job result; it does not mean the data is ready.

## Response and pagination

[`response.example.json`](response.example.json) is a synthetic structure example,
not real user comments or a guarantee of complete coverage.

- `data.data.comments`: top-level comments in this fixture. Business fields may
  be absent or null; the script preserves the entire response without reshaping it.
- `meta.api_name` and `meta.request_id`: operation and business request identity.
- `meta.credits_charged`: actual settled Credits. The fixture's value is illustrative.
- `meta.next_input`: the complete validated input for the next page, or null.
- `X-KlearData-Request-ID`: identity of an HTTP attempt, distinct from the business ID.

An empty comments array can be a valid charged result. Check the HTTP status and
metadata as well as business data. One page does not represent all comments.

If `meta.next_input` is a nonempty object, copy the **whole object** into `input`
in `next-request.json`. Set that page's budget, generate a new key, and save its
response separately, for example as `page2.json`. Stop when `next_input` is null.
Do not build a cursor from raw tokens in the business data.

## Pending jobs and recovery

For HTTP 202, keep `job_id` and `status_url` and read the original result according
to the returned instructions. Saved results use
`GET /v1/native/results/{query_id}`; the ID is the original `job_id` or the successful
response's `meta.request_id`. Reading a saved result does not request another page.

Use the original ID below. Keep the configured service origin when sending credentials:

Set the original ID, then encode it with either runtime:

```sh
RESULT_ID='<original business request ID>'
```

Python:

```sh
RESULT_PATH="$(python3 -c 'import sys; from urllib.parse import quote; print(quote(sys.argv[1], safe=""))' "$RESULT_ID")"
```

Node.js (no Python dependency):

```sh
RESULT_PATH="$(node -e 'process.stdout.write(encodeURIComponent(process.argv[1]))' "$RESULT_ID")"
```

Read the saved result:

```sh
curl --silent --show-error --fail-with-body --max-time 30 \
  "$KLEARDATA_BASE_URL/v1/native/results/$RESULT_PATH" \
  --header "Authorization: Bearer $KLEARDATA_API_KEY" \
  --dump-header saved-result.headers --output saved-result.json \
  --write-out '%{stderr}HTTP %{http_code}\n'
```

If the job remains pending, follow its waiting instructions using the same identity.
A timeout does not establish that the request was not executed or charged. Follow
`error.code`, `hint`, and `next_action`; retain the original key and do not automatically
resubmit. Honor `Retry-After` only when provided. A terminal failed request replays
the same stored outcome; another paid execution needs a new key and an approved budget.
Do not infer that you need to recharge or reauthorize from an HTTP status alone.

See [authentication](https://docs.kleardata.ai/api/authentication),
[calling and billing](https://docs.kleardata.ai/api/calling), and
[error recovery](https://docs.kleardata.ai/api/errors).
