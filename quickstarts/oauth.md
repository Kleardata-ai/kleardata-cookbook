# API Key and OAuth programmatic access

[中文](oauth.zh-CN.md) · [REST quickstart](rest.md) · [Common setup](../examples/README.md)

This repository connects only to **KlearData production**, `https://api.kleardata.ai`.
Python 3.12+ and Node.js 22+ recipes accept one API key or one OAuth token file.
Configuring both is rejected locally.

## Choose a credential

| Item | API key | OAuth |
| --- | --- | --- |
| Use case | Your trusted server scripts, backend or CI | Applications acting with a user's consent; personal connections |
| First setup | Create a key in the [Dashboard](https://dashboard.kleardata.ai/) | Browser login and consent; client registration alone grants no account access |
| Header | `Authorization: Bearer <API_KEY>` | `Authorization: Bearer <ACCESS_TOKEN>` |
| Business API | Same paths, parameters, idempotency and result recovery | Same |
| Permissions and limits | Account access plus key scope, daily cap and other key limits | Account subscription plus connection scope; shared account business limits |
| Billing | Account wallet; a key's daily allowance is a budget | Authorized account wallet; authorization does not waive charges or budget approval |
| `/v1/usage` | Key quota, daily usage and recorded calls; daily remaining Credits are not account balance | Account available balance, wallet total, reservations, refund holds and usage |
| Maintenance | No refresh; keep the key valid and active | Refresh expiring access tokens and persist the rotated pair together |
| Revocation | Manage the key in the Dashboard | Revoke the authorized connection; see the official guide |

Keep both credential types server-side. Never publish OAuth tokens in a shared
frontend or ask for the user's password. First authorization requires browser
consent. Supported grants are authorization code and refresh token, not
`client_credentials` or Device Flow.

## API key: run a recipe

```sh
uv sync --frozen
unset KLEARDATA_OAUTH_TOKEN_FILE
export KLEARDATA_BASE_URL='https://api.kleardata.ai'
export KLEARDATA_API_KEY='<your KlearData API key>'
```

Prepare an explicit request and budget using the [API recipes](../examples/README.md).
Their cURL commands use an API key. REST environment variables now use the
`KLEARDATA_` prefix; update your own environment when migrating older recipes.
The published CLI retains its own configuration; see the [CLI guide](cli.md).

## OAuth: authorize, then run the same recipe

Run on the machine with your browser. Store credentials privately outside this
repository. Choose one language for first authorization; both implementations
share the token file format.

```sh
uv sync --frozen
unset KLEARDATA_API_KEY
export KLEARDATA_BASE_URL='https://api.kleardata.ai'
export KLEARDATA_OAUTH_TOKEN_FILE="$HOME/.config/kleardata/cookbook-oauth.json"
```

Python:

```sh
uv run --frozen python examples/authentication/oauth/python/main.py
```

Node.js:

```sh
node examples/authentication/oauth/nodejs/main.mjs
```

First run reads the published OAuth scope, registers a public client and prints a KlearData authorization URL;
Python also attempts to open your default browser. A random loopback port waits
for the callback, verifies state, a single code and PKCE S256, then exchanges the
code. The callback waits 180 seconds; HTTP requests time out after 15 seconds.
Requests do not follow redirects. Tokens and full error responses are not logged.

The program atomically saves the client ID, access/refresh token pair, expiry and
KlearData origin in a `0600` file. Never upload it or paste it into an issue.
Use one process per file. Production services need HTTPS callbacks, session-bound
state/verifiers, secure credential storage and serialized refreshes; these are
local, single-process examples.

Run the same command again to refresh 60 seconds before expiry and read the free
`/v1/usage` endpoint. A 401 on this GET causes at most one refresh and reread;
other failures stop. Output contains only `balance` (available Credits),
`wallet_balance` (wallet total), `reserved_balance` and `refund_holds`.
`total_credits` is consumption, not remaining balance.

Keep these environment variables and run any existing Python or Node.js business
recipe. Recipes read the file's access token and stop locally on expiry;
they **never refresh and automatically resend a paid POST**. Refresh first, then
recover using the original job and idempotency key. Keep the same authorized
connection for creation, polling and result reads; changing credentials does not
resolve an unknown task outcome.

## Protocol and recovery

The [official OAuth guide](https://docs.kleardata.ai/oauth) and
[public metadata](https://api.kleardata.ai/.well-known/oauth-authorization-server)
publish `/register`, `/authorize` and `/token`, with public-client authentication
`none` and no client secret. The examples read `scopes_supported` at authorization
time and use the single published scope unchanged. Missing, malformed or multiple
scopes stop authorization for review rather than guessing permissions.
REST tokens also use `resource=https://api.kleardata.ai/mcp`, not a
business endpoint path.

`invalid_grant` requires reauthorization. For `invalid_client` or `invalid_request`,
check registration, redirect URI, PKCE, resource and form encoding. A timed-out
code exchange or refresh may have consumed its credential: never blindly retry.
Stop if a rotated pair cannot be saved; never fall back to the old refresh token.
After confirming reauthorization is needed, move the old file to a private backup
and run the example again. Respect Retry-After for 429; do not retry indefinitely.

[Authentication](https://docs.kleardata.ai/api/authentication) · [Calling and billing](https://docs.kleardata.ai/api/calling) · [Error recovery](https://docs.kleardata.ai/api/errors)
