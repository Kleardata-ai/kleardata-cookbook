# Xiaohongshu recipes: running and recovery

[简体中文](README.zh-CN.md) · [Cookbook](../../README.md) · [Complete workflow](keyword_to_comments/)

Want to try comments analysis without an account? Start with the
[synthetic comments → CSV → insights case](comments_to_insights/). It uses only
Python 3.12+ standard library, has matching English/Chinese outputs and makes no API calls.

Run all examples from the **repository root** so Python can import the shared
request boundary. Python 3.12+ uses httpx; Node.js 22+ uses native fetch. Clone or
download the whole repository; an individual entrypoint depends on `examples/_shared/`.

```sh
uv sync --frozen
export KLEARDATA_BASE_URL='https://api.kleardata.ai'
export KLEARDATA_API_KEY='<your KlearData API key>'
```

These examples connect only to **KlearData production**. Never commit credentials or private results.

Python / Node.js also support OAuth: [comparison and complete authorization code](../../quickstarts/oauth.md). cURL examples use an API key.

## Fixed versions

This workflow uses **search v2, detail v2, comments v1**. The shared clients enforce
the matching HTTP version and exact `meta.api_name`; they do not switch versions.
`data_projection_version=business-data-v1` describes the business envelope, not
the HTTP operation version. Saved results for all three use the common `/v1/native/results/{query_id}` endpoint.

## One logical request, one saved key

Each recipe has a synthetic request file. Copy it to `request.json` once, replace
the required placeholder, and explicitly approve its `max_credits`. The example's
8 Credits is a budget cap, not a price promise. Check the current official price.

Generate a key only for a **new logical request**, and retain it with that request.
Choose the command for your installed runtime:

```sh
REQUEST_KEY="$(python3 -c 'import uuid; print(uuid.uuid4())')"
```

```sh
REQUEST_KEY="$(node --input-type=module -e 'import { randomUUID } from "node:crypto"; console.log(randomUUID())')"
```

Use either Python or Node.js for a request. Replaying the same input uses its original
key; changing input, operation, or page needs a different key and its own budget.
Do not regenerate keys during recovery. Redirection with `>` overwrites an existing
local file, so use a new output filename when preserving earlier responses.

## Understand the exit code

| Exit | Meaning |
| --- | --- |
| `0` | HTTP 200, expected operation and request identity, actual Credits within the supplied budget |
| `1` | Invalid local configuration/input or a non-200/202 response; inspect the response and error instructions |
| `2` | Pending, unknown network outcome, or unverifiable response; retain the original input and key |

Each script sends one POST with a 130-second deadline, prints the complete response
to stdout, and puts its own diagnostics on stderr. No polling, pagination, retry or
new paid execution happens automatically. A valid empty page can still be charged.
The scripts check transport metadata, not the completeness of all business data.

## Pending or saved results

For HTTP 202, keep the original `job_id` and `status_url`. Follow the returned waiting
instructions; do not submit the next workflow step while the result is unresolved.
Saved reads use `GET /v1/native/results/{query_id}`. Use the original `job_id`.
In a successful `meta.request_id`, keep the complete native ID starting at
`nsearch_` and omit any preceding display label. Preserve the full response
unchanged. Encode the raw ID with one runtime:

```sh
RESULT_ID='<original raw nsearch_ job ID>'
RESULT_PATH="$(python3 -c 'import sys; from urllib.parse import quote; print(quote(sys.argv[1], safe=""))' "$RESULT_ID")"
```

```sh
RESULT_ID='<original raw nsearch_ job ID>'
RESULT_PATH="$(node -e 'process.stdout.write(encodeURIComponent(process.argv[1]))' "$RESULT_ID")"
```

Choose a new local filename if `saved-result.json` already contains useful data:

```sh
curl --silent --show-error --fail-with-body --max-time 30 \
  "$KLEARDATA_BASE_URL/v1/native/results/$RESULT_PATH" \
  --header "Authorization: Bearer $KLEARDATA_API_KEY" \
  --output examples/xiaohongshu/saved-result.json \
  --write-out '%{stderr}HTTP %{http_code}\n'
```

GET does not create another data request. A timeout does not prove that execution
or charging did not happen. Follow `error.code`, `hint`, `next_action` and a provided
`Retry-After`; an HTTP status alone does not justify recharge, reauthorization or
another request. Terminal failures replay their original outcome.

## Pagination and verification

Where the capability provides a non-null `meta.next_input`, copy the **entire object**
into the next request's `input`, confirm that page's budget, and use a new key. Null
means that no validated next page was provided. Do not construct cursors from raw
business tokens. A page does not claim complete platform coverage.

Public KlearData production documentation was checked on 2026-12-28. Fixtures are
synthetic. The [dated live receipt](../../docs/acceptance/xiaohongshu-2026-12-28.md)
records the one-page workflow separately from offline tests. Official contracts:
[authentication](https://docs.kleardata.ai/api/authentication),
[calling and billing](https://docs.kleardata.ai/api/calling),
[recovery](https://docs.kleardata.ai/api/errors).

Comments v1 first and second pages passed live verification on 2026-12-29. Follow
[the comments recipe](note_comments/#continue-exactly-one-more-page) for explicit
preparation, requests and per-page CSV; see the [two-page receipt](../../docs/acceptance/xiaohongshu-comments-pagination-2026-12-29.md)
for results and charges. Each page still needs its own budget and key; complete
pagination coverage is not established.

A third comments page was separately verified on 2026-12-29. See the
[bounded pagination steps](pagination/) and [third-page receipt](../../docs/acceptance/xiaohongshu-comments-page3-2026-12-29.md).
