# From a keyword to one Douyin video's detail

[简体中文](README.zh-CN.md) · [Cookbook](../../../README.md) · [Setup](../README.md)

Latest: [2026-12-30 KlearData production acceptance](../../../docs/acceptance/social-oauth-live-2026-12-30.md).

Find a relevant video, then preserve its full detail response. This task combines
two real API recipe entrypoints; it does not perform a bulk crawl or analyze the
media itself. **Offline workflow verified with synthetic HTTP; live acceptance pending.**

## Scope and budget

| Step | Recipe | API | Example cap |
| --- | --- | --- | --- |
| One search page | [video_search](../video_search/) | POST /v1/native/social/douyin/videos/search | 17 Credits |
| One selected detail | [video_detail](../video_detail/) | POST /v1/native/social/douyin/videos/detail | 8 Credits |

At most two new logical requests: **25 Credits total** is the example ceiling,
not a price promise or authorization. Use different keys for search and detail.
Keep a request's original key for replay; changing input/page/operation needs a
separate key and budget. Saved-result reads do not purchase another page.

## 1. Search and select a video

Run [search](../video_search/) with `input.keyword` and the example's
`content_type: "1"`, save a confirmed success as
`examples/douyin/video_search/page1.json`, then inspect the actual returned video
records. The synthetic example uses `data.data.aweme_list[].aweme_id`; other
published shapes include `data[].aweme_info.aweme_id`, `items[].aweme_info.aweme_id` and
`itemList[].AwemeInfo.AwemeId`. Do not flatten or silently discard the full response.

Choose **one** relevant record with a nonempty string video ID and retain its
relationship to the original result. An explicit empty array stops the workflow;
a missing/null list or invalid ID means selection is unconfirmed, not zero matches.
Pending, failed or unknown search outcomes also stop the chain. Do not substitute
an author ID, thumbnail, URL, search snippet or a guessed identifier for the video.

## 2. Read the selected video's detail

Put that same value in `input.video_id` for [detail](../video_detail/), confirm its
budget, use a new key and save the complete result as
`examples/douyin/video_detail/page1.json`. Check the returned
`data.data.aweme_detail.aweme_id` when that shape is present. Missing or mismatched
identity stops the interpretation; do not infer a match from a similar description.

Preserve fields and full URL parameters. A `desc` can contain markup; display it
as untrusted text. Statistics and descriptions are not a transcript, verified
truth, sales or purchase behavior. No comments, authors, extra search pages,
media download, speech transcription or recurring monitor is requested here.

## Try the selection step without a key

This local command uses only the synthetic fixture and prints a detail request.
It does not send HTTP or create a result:

```sh
python3 - <<'PY'
import json
from pathlib import Path

page = json.loads(Path("examples/douyin/video_search/response.example.json").read_text())
video_id = page["data"]["data"]["aweme_list"][0]["aweme_id"]
print(json.dumps({"input": {"video_id": video_id}, "max_credits": 8}, indent=2))
PY
```

It prints `video_id: synthetic-video-1` and an 8-Credit cap. The printed synthetic
ID is a structural illustration, not an ID to purchase from production.

## Verification and recovery

[Offline scope](../../../docs/acceptance/douyin-offline-2026-12-29.md) records route,
identity, response preservation and rejection/unknown-outcome tests. The two-step
Python test invokes the actual entrypoints and checks the selected ID, distinct
keys and combined budget. Node.js tests independently check both API clients.

```sh
uv run --frozen python -m pytest -q tests/test_douyin_recipes.py
node --test tests/douyin_recipes.test.mjs
```

For real acceptance, use the operation's current account permissions and prices;
record the actual service/environment and date without committing private data.
Use [original-result recovery](../README.md#pending-and-saved-results) after 202 or
uncertainty. This offline observation does not establish live availability.
