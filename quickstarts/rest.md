# REST quickstart

[简体中文](rest.zh-CN.md) · [Cookbook](../README.md)

Use REST when writing a program or validating one HTTP request. The cookbook
examples default to **KlearData production** at `https://api.kleardata.ai`.

## Discover without a key

From a terminal with cURL 7.76+, read the public capability catalog:

```sh
export KLEARDATA_BASE_URL='https://api.kleardata.ai'
curl --silent --show-error --fail-with-body --max-time 30 \
  "$KLEARDATA_BASE_URL/v1/public/capabilities?view=reference"
```

This read is anonymous and free. Follow a capability's documentation and check its
entrypoint status. Catalog visibility does not grant account access.

## Run one task

Create your own API key in the [Dashboard](https://dashboard.kleardata.ai/).
Start with the [keyword-to-comments workflow](../examples/xiaohongshu/keyword_to_comments/)
for Python, Node.js, or cURL. It supplies an explicit request budget and idempotency
key, saves a full response, and explains pending jobs and result reads.

The version-correct workflow has a [dated live acceptance receipt](../docs/acceptance/xiaohongshu-2026-12-28.md). A successful empty
page may still be charged. Keep the same input and key for the same logical request;
a new page needs a new key and its own budget.

KlearData users explicitly select their own origin and matching credentials; no
example switches origins automatically. OAuth programs should follow the
[programmatic OAuth guide](https://docs.kleardata.ai/oauth).

## Contract and verification

- [Authentication](https://docs.kleardata.ai/api/authentication)
- [Calling and billing](https://docs.kleardata.ai/api/calling)
- [Error recovery](https://docs.kleardata.ai/api/errors)

Record the service, date, operation, runtime version, and observed outcome when
running a live check. Do not publish credentials or real comment contents.
