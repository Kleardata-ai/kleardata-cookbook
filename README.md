# KlearData Cookbook

[简体中文](README.zh-CN.md) · [API documentation](https://docs.kleardata.ai/) · [Dashboard](https://dashboard.kleardata.ai/)

Practical Python and cURL recipes for the KlearData API. Start with one bounded
request, keep its complete JSON response, and fetch another page only when needed.

## Recipes

| Recipe | Operation | Verification |
| --- | --- | --- |
| [Xiaohongshu / RED note comments](examples/xiaohongshu/note_comments/) | `social.xhs.note.comments` | Offline tested; live acceptance pending |

The first recipe is a candidate. Its response fixture is synthetic; successful
live execution, successful replay, and saved-result retrieval still need acceptance.

## Get started

1. Open the recipe and check its verification status.
2. Create an API key in the [KlearData Dashboard](https://dashboard.kleardata.ai/).
3. Set your key locally, replace the example input, and confirm the request budget.
4. Run either the Python or cURL example. Each page is a separate request.

Examples do not automatically retry, paginate, or switch services. A timeout does
not establish whether the original request completed. Keep its idempotency key
and follow the returned recovery instructions before another paid execution.

Credentials and generated response files stay local. Committed response fixtures
contain synthetic data only. See [authentication](https://docs.kleardata.ai/api/authentication),
[calling and billing](https://docs.kleardata.ai/api/calling), and
[error recovery](https://docs.kleardata.ai/api/errors) for the service contract.

## Development

Python 3.12+ and [uv](https://docs.astral.sh/uv/) are required for the local checks:

```sh
uv sync --frozen --group dev
uv run --frozen python -m pytest -q
uv run --frozen ruff check .
```

Tests use a mocked HTTP transport and make no API purchases. Public API contracts
remain in the linked documentation; this repository contains clients and examples.

## License

[MIT](LICENSE).
