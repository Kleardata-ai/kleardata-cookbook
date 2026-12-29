# Read replies under a Xiaohongshu comment

[简体中文](README.zh-CN.md) · [Run and recover](../README.md) · [Pagination rules](../README.md#pagination-and-verification)

**Offline tested; live reply retrieval remains blocked on 2026-12-29.**
See the [current acceptance receipt](../../../docs/acceptance/xiaohongshu-replies-2026-12-29.md). The committed JSON is synthetic.
The v1 reply operation is independent of the note's top-level comments operation.

`POST /v1/native/social/xhs/comments/replies` · `social.xhs.comment.replies` ·
[API reference](https://docs.kleardata.ai/capabilities/native-http%3Asocial.xhs.comment.replies)

## Select a parent

Use a confirmed [comments v1 result](../note_comments/) and select a comment with a
nonempty `id`; a positive `sub_comment_count` is useful when choosing a live example.
Keep that comment's note ID and use its `id` as `input.comment_id`. These identify
one reply thread. A note ID alone does not identify a parent comment.

## Run one page

From the repository root, complete the [shared setup](../README.md), then copy the
request once. Replace both placeholders and approve the explicit budget.

```sh
RECIPE=examples/xiaohongshu/comment_replies
cp -n "$RECIPE/request.example.json" "$RECIPE/request.json"
```

Generate a new `REQUEST_KEY` using the shared guide, and choose one client:

```sh
uv run --frozen python -m examples.xiaohongshu.comment_replies.python.main \
  --input "$RECIPE/request.json" --idempotency-key "$REQUEST_KEY" > "$RECIPE/page1.json"
```

```sh
node "$RECIPE/nodejs/main.mjs" \
  --input "$RECIPE/request.json" --idempotency-key "$REQUEST_KEY" > "$RECIPE/page1.json"
```

cURL 7.76+:

```sh
curl --silent --show-error --fail-with-body --max-time 130 \
  --request POST "$KLEARDATA_BASE_URL/v1/native/social/xhs/comments/replies" \
  --header "Authorization: Bearer $KLEARDATA_API_KEY" \
  --header "Idempotency-Key: $REQUEST_KEY" \
  --header 'Content-Type: application/json' --data-binary @"$RECIPE/request.json" \
  --dump-header "$RECIPE/page1-curl.headers" --output "$RECIPE/page1-curl.json" \
  --write-out '%{stderr}HTTP %{http_code}\n'
```

## Understand and continue

The synthetic business array is `data.data.comments[]`. Preserve the complete JSON,
including any additional reply fields. The existing top-level-comments CSV exporter
rejects reply envelopes; it does not silently mix replies into parent-comment rows.

The optional reply pagination field is **start**, while note comments use **cursor**.
Copy the whole validated `meta.next_input` into the next request; it must retain the
same `note_id` and `comment_id`. Do not construct start from a raw token in data or
use another thread's continuation. A null next input ends this observed thread.
See the [shared pagination rules](../README.md#pagination-and-verification).

`max_credits: 8` caps one request; it does not promise a unit price. Each new reply
page needs a new key and budget. Replays retain the original input/key, and GET
reads retain the original result identity. Neither client automatically retries,
paginates, follows redirects or switches versions. Follow returned recovery instructions.
