# API examples: shared setup and recovery

[简体中文](README.zh-CN.md) · [Cookbook](../README.md)

Run recipes from the repository root. Python 3.12+ uses httpx; Node.js 22+ uses
native fetch. Download the whole repository because entrypoints reuse
`examples/_shared/`. Start with the task's published method, path, version and
account access; parameters are platform-specific.

```sh
uv sync --frozen
export KLEARDATA_BASE_URL='https://api.kleardata.ai'
export KLEARDATA_API_KEY='<your KlearData API key>'
```

This explicitly selects **KlearData production**. Do not substitute another
service's credentials or commit private results and keys. Each recipe's request
fixture has a budget cap; check current prices and approve any real purchase first.
Valid empty pages can be charged. A cap is not an actual price or authorization.

Python / Node.js also support OAuth: [comparison and complete authorization code](../quickstarts/oauth.md). cURL examples use an API key.

## One new request, one retained key

Generate a key only for a new logical request. Choose a runtime and retain the
value with that request's body:

```sh
REQUEST_KEY="$(python3 -c 'import uuid; print(uuid.uuid4())')"
```

```sh
REQUEST_KEY="$(node --input-type=module -e 'import { randomUUID } from "node:crypto"; console.log(randomUUID())')"
```

Choose one client for a purchase. Replaying the same body uses its original key.
Changing operation, page or input needs a separate key and budget. Do not rotate
keys to bypass an unresolved result. Both clients preserve full response text,
write diagnostics to stderr, and send one POST with a 130-second deadline and no
automatic retry, polling, redirects or pagination. A success exit checks transport
metadata, not whether all business fields or identities can support your conclusion.

| Exit | Meaning |
| --- | --- |
| 0 | HTTP 200, expected operation and original request identity, charge within cap |
| 1 | Invalid local configuration/input or API rejection; inspect the actual response |
| 2 | Pending, transport outcome unknown, invalid JSON or unverifiable metadata |

## Pending and saved results

HTTP 202: keep the original job_id, status_url and waiting guidance. Read that
original task before starting the next step. A timeout does not prove no execution
or charge happened. Follow the returned error code, hint, next action and waiting
evidence. A terminal failure replays its original outcome; a new key is not an
automatic retry permission.

These recipes read saved results with `GET /v1/native/results/{query_id}`. Use the
original `job_id`. In a successful `meta.request_id`, a display label may precede
the native `nsearch_` ID: keep the complete ID starting at `nsearch_` and omit only
that label. Preserve the full response unchanged. A saved read does not purchase
data again. The following example writes to an ignored local result file; choose a
new output name before replacing useful data.

```sh
RESULT_ID='<original raw nsearch_ job ID>'
RESULT_PATH="$(python3 -c 'import sys; from urllib.parse import quote; print(quote(sys.argv[1], safe=""))' "$RESULT_ID")"
curl --silent --show-error --fail-with-body --max-time 30 \
  "$KLEARDATA_BASE_URL/v1/native/results/$RESULT_PATH" \
  --header "Authorization: Bearer $KLEARDATA_API_KEY" \
  --output examples/kuaishou/saved-result.json \
  --write-out '%{stderr}HTTP %{http_code}\n'
```

A separately approved next page uses a complete non-null `meta.next_input`, a
new key and its own cap. Keep every input field; do not splice another platform's
cursor or interpret `has_more` alone as a valid next request. Null means that no
validated next input is provided. Per-task examples state their own page boundary.

## Evidence and verification

Preserve complete JSON. Treat descriptions and markup as untrusted text, keep
IDs exact and distinguish explicit empty arrays from missing data and failures.
When JavaScript would round a numeric ID, stop rather than buy details with a
rounded string. Synthetic fixtures and offline tests are not live availability,
client compatibility or complete-coverage evidence. Paid API acceptance is separate
from the required offline Cookbook CI.

[Authentication](https://docs.kleardata.ai/api/authentication) · [Calling rules](https://docs.kleardata.ai/api/calling) · [Recovery](https://docs.kleardata.ai/api/errors)
