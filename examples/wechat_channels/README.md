# WeChat Channels content API examples

[简体中文](README.zh-CN.md) · [Cookbook](../../README.md) · [Shared setup/recovery](../README.md)

Latest: [2026-12-30 KlearData production acceptance](../../docs/acceptance/social-oauth-live-2026-12-30.md).

| Task | Contract | Scope |
| --- | --- | --- |
| [Content search](video_search/) | v1 | One page |
| [Video detail](video_detail/) | v1 | One identified work |
| [Workflow and boundaries](channel_search_to_video/) | Composes the recipes | Continue only with confirmed identity |

Python 3.12+, Node.js 22+, cURL and synthetic fixtures are provided.
**Offline tested; live retrieval pending.** [Verification scope](../../docs/acceptance/kuaishou-channels-offline-2026-12-29.md).
Channels search requires a finder username and searches within that channel; doc_id is not a detail reference.
