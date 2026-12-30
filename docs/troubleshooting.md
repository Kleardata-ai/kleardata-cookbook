# Troubleshooting

[中文](troubleshooting.zh-CN.md) · [Cookbook](../README.md) · [No-key demo](../quickstarts/offline.md)

Keep the original input, idempotency key and any returned task reference. Read
`error.code`, `hint`, `next_action` and waiting guidance before another action.
The links below point to the existing instructions; API contracts remain in the
[official error guide](https://docs.kleardata.ai/api/errors).

| Symptom | First action | Continue with |
| --- | --- | --- |
| Local import/configuration error | Run from the repository root; use Python 3.12+ or Node.js 22+ as the recipe requires. API recipes need exactly one credential source. | [Offline setup](../quickstarts/offline.md), [common setup](../examples/README.md) |
| HTTP 401 or 403 | Check that credentials belong to KlearData production and the account has access. Refresh an expired OAuth token through the quickstart; do not repeatedly log in or switch accounts to recover a task. | [API Key/OAuth selection and recovery](../quickstarts/oauth.md) |
| Insufficient Credits or max_credits_too_low | Compare the quoted charge with the explicit cap and the applicable quota. Confirm any new budget before another submission; a cap is not an advertised price. | [Key quota versus account balance](../quickstarts/oauth.md), [calling rules](https://docs.kleardata.ai/api/calling) |
| HTTP 202 | The original task is pending. Keep job_id/status_url and follow the returned waiting guidance before reading that task. | [Pending and saved results](../examples/README.md#pending-and-saved-results) |
| Timeout or unknown outcome | Stop the workflow. An interrupted connection does not prove the task was unexecuted or free. Read the original result when its reference is available; otherwise follow original-request recovery with the saved body/key. | [Common recovery](../examples/README.md#pending-and-saved-results), [official error guide](https://docs.kleardata.ai/api/errors) |
| HTTP 429 | Honor Retry-After when present and check the returned recovery action. Do not bypass limits by creating replacement keys or changing credentials. | [Limits and recovery](https://docs.kleardata.ai/api/errors) |

## Credentials and usage

Only `https://api.kleardata.ai` is supported by these REST recipes. Configure one
of `KLEARDATA_API_KEY` or `KLEARDATA_OAUTH_TOKEN_FILE`; the Python/Node.js recipes
reject both being set. Their paid requests do not automatically refresh or retry.
Use the OAuth quickstart to refresh before recovering the original task.

For API keys, `/v1/usage` reports the key's quota and usage, not account balance.
OAuth exposes the authorized account's balance and reservations. Missing output,
a pending response and an explicit empty successful page are different outcomes;
a valid empty page can still be charged. See the
[full authentication comparison](../quickstarts/oauth.md).

## Report a reproducible problem

Use the [issue template](../.github/ISSUE_TEMPLATE/cookbook_issue.md) or
[open a Cookbook issue](https://github.com/Kleardata-ai/kleardata-cookbook/issues/new?template=cookbook_issue.md).
Include the recipe path, commit/runtime versions, a minimal sanitized command,
expected versus actual behavior, HTTP/exit status and public error code.
State whether the problem is local or appeared during an authorized live call.

GitHub issues are public. Remove API keys, access/refresh tokens, cookies,
Authorization headers, private URLs and real personal data. Use synthetic input
and redacted request references; share full private evidence only through a
private support channel. Do not run another paid call merely to complete a report.
