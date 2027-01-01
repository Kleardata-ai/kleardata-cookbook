# KlearData Postman starter

[中文](README.zh-CN.md) · [Cookbook](../README.md) · [API Key and OAuth](../quickstarts/oauth.md)

Package **1.2.0**: four-platform starter with English and Chinese synthetic Examples.
Each of the nine paid requests has two saved Examples; choose English or 中文.
These localized examples do not translate live API responses.
The bilingual Collection is published as a separate copy; earlier links remain available.
The blank environment remains at 1.1.0 because its configuration is unchanged.
[Acceptance and publication status](../docs/acceptance/postman-social-2026-12-31.md).
[1.1.1 publication check](../docs/acceptance/postman-maintenance-2026-12-31.md).
[Bilingual Examples verification](../docs/acceptance/bilingual-examples-2027-01-01.md).

Browse the [public workspace](https://www.postman.com/tqt-123-s-team/workspace/kleardata-api-cookbook),
[Collection](https://www.postman.com/tqt-123-s-team/kleardata-api-cookbook/collection/6valuf4/kleardata-social-media-starter-english-chinese),
and [blank environment](https://www.postman.com/tqt-123-s-team/kleardata-api-cookbook/environment/1965505-5d231d5c-936a-4cbb-a7e6-eea2f24801ae)
without signing in. Review the synthetic Examples first; keep live credentials
and responses in your own private workspace.

Import the [Collection v2.1 file](kleardata.postman_collection.json) and
[blank environment template](kleardata.postman_environment.example.json) into a
current Postman client supporting `pm.execution.skipRequest`. This starter uses
**KlearData production**, `https://api.kleardata.ai`, with an API Key. It covers
search/detail requests for Xiaohongshu, Douyin, Kuaishou and WeChat Channels,
one Xiaohongshu top-level comments page, and original-result reads. No account
credentials or real result data are included. The response Examples are synthetic,
not responses from a live call.

## Import and configure

1. Download these two JSON files or clone the Cookbook. In Postman choose
   **Import**, select both files, and select the imported environment.
2. Keep `base_url` at `https://api.kleardata.ai`. Store your own API Key as a private
   local value of `api_key`; avoid sharing or syncing it. The secret type masks
   the value in the UI; it does not make an exported environment safe to publish.
3. Set the request timeout to **130000 ms** in the client settings and keep
   automatic redirects disabled. The Collection also declares `followRedirects=false`.
4. Leave `confirm_paid_request=false` and all keys/bindings/result IDs blank
   initially. Review the synthetic response Examples without sending requests.

For OAuth, follow the [existing Python/Node.js authorization guide](../quickstarts/oauth.md).
This Postman package documents API Key use; it does not run OAuth login,
refresh a token or replace your existing connection automatically. The API-Key
and OAuth permission, usage and billing differences remain in that guide.

## Send exactly one paid request

| Request | Public route | Input | Initial cap |
| --- | --- | --- | --- |
| Search notes v2 | POST /v2/native/social/xhs/notes/search | query, page | 8 Credits |
| Read note v2 | POST /v2/native/social/xhs/notes/detail | note_id | 8 Credits |
| Read comments v1 | POST /v1/native/social/xhs/notes/comments | note_id | 8 Credits |
| Search Douyin videos v1 | POST /v1/native/social/douyin/videos/search | keyword | 17 Credits |
| Read Douyin video v1 | POST /v1/native/social/douyin/videos/detail | video_id | 8 Credits |
| Search Kuaishou videos v1 | POST /v1/native/social/kuaishou/videos/search | keyword | 24 Credits |
| Read Kuaishou video v2 | POST /v2/native/social/kuaishou/videos/detail | photo_id | 8 Credits |
| Search within a WeChat Channel v1 | POST /v1/native/social/wechat-channels/videos/search | username, keyword | 17 Credits |
| Read WeChat Channels video v1 | POST /v1/native/social/wechat-channels/videos/detail | object_id | 17 Credits |
| Read original result | GET /v1/native/results/{query_id} | result_id in the environment | No new purchase |

These caps match the Cookbook request examples, not a price promise or purchase
permission. Each row applies to one separately confirmed logical request.
Choose only the requests needed for your task; check current prices and account
access before sending. A valid empty page can be charged. Saved reads and
same-key replays are not new purchases.

For each paid request, open its Body, replace the `REPLACE_WITH_...` values with
literal JSON strings, and review `max_credits`. Use the complete body: nested
Postman variables are deliberately not expanded by this starter. Then set the
private environment's `confirm_paid_request` to the string `true` and click
**Send** for that one request. Approval resets to `false`, including on rejected
local input. A runner also stops after an executed request; prefer individual
Send operations and never schedule a paid collection run.

Choose the platform and read its existing [recipe](../examples/README.md).
For Xiaohongshu, select a real note ID from confirmed search results for detail
and comments. Douyin uses video_id; Kuaishou v2 accepts its documented photo_id
reference. Keep IDs as strings. The Collection does not select an item, chain
purchases, loop or paginate; synthetic Examples never qualify a live request.

WeChat Channels searches **within an already known Channel**, using its exact
v2_<hex>@finder username and a keyword of at most 100 Unicode characters.
This Postman detail template supports a numeric-string object_id of up to 32
digits. A search doc_id cannot replace it. Use an independently confirmed object
reference, or follow the [Python/Node.js detail recipe](../examples/wechat_channels/video_detail/)
for export/share references; a search result alone may not qualify a detail call.

A first approved send generates an idempotency key only if the request's slot
is empty. Before sending it records that key and the exact body/route together:

| Request | Original key | Saved input binding |
| --- | --- | --- |
| Search | search_key | search_binding |
| Detail | detail_key | detail_binding |
| Comments | comments_key | comments_binding |
| Douyin search | douyin_search_key | douyin_search_binding |
| Douyin detail | douyin_detail_key | douyin_detail_binding |
| Kuaishou search | kuaishou_search_key | kuaishou_search_binding |
| Kuaishou detail | kuaishou_detail_key | kuaishou_detail_binding |
| Channels search | channels_search_key | channels_search_binding |
| Channels detail | channels_detail_key | channels_detail_binding |

Retain these private values. Replaying with the original input, key and a new
one-shot confirmation preserves the same task. Editing the body or replacing or
clearing a key while its binding exists is blocked. For an explicitly authorized
new logical request or page, first resolve the previous task, save its complete
response and private environment, then clear only that slot's key and binding
and prepare its new input/cap. Never clear them to bypass an unknown outcome.

## Read the original result

A confirmed HTTP 200 or a pending HTTP 202 records the raw `result_id` when a
valid original identity is available. Some failure envelopes also provide an
original job ID. Select **Read original result** and click Send; it requires an
API Key and result ID, but no paid confirmation. It does not poll automatically.

When entering an ID manually, use the original job ID. For a successful display
ID, keep the complete native ID starting at `nsearch_` and omit any preceding
display label. The client recognizes this native-ID format without depending on
the label's text. It builds the fixed KlearData result URL rather than following an arbitrary
returned URL. A saved GET must match that requested identity to pass its test.

- **200**: tests verify the operation, original identity, data envelope and charged
  Credits. Paid responses must stay within the body cap. Save the complete JSON;
  a passed metadata test does not verify every business field or full coverage.
- **202**: tests recognize a pending original task, not completed data. Respect
  `poll_after_seconds` and the returned recovery action before another GET.
- **Other statuses / non-JSON**: the completion assertion fails. Read the actual
  `error.code`, `hint` and `next_action`; no retry or replacement key is created.
- **Timeout**: execution and fees may be unknown. Keep the body, original key and
  any earlier task reference; follow [original-task recovery](../examples/README.md#pending-and-saved-results).
  `result_id` may be blank when no response identity arrived.

Only use a nonempty, complete `meta.next_input` from confirmed success for a
separately authorized next page. Do not invent or splice cursors. This starter
sends each page explicitly and stops on unconfirmed results.

## Publish and update

1. Maintain the two JSON files here, increment info.version for a package release,
   and record the source Git commit and acceptance date in the public workspace README.
2. Pass Cookbook CI and review all credentials, keys, bindings and real-response
   data before distribution. Always distribute the fresh blank environment.
3. Keep the public workspace URL stable. Update its Collection/environment from
   the repository files. If Postman imports a new asset, verify its links before
   updating this guide and the workspace README; retain the older entry for
   existing links and identify the current package clearly.
4. Fork the public Collection into a private workspace, import the blank environment,
   and check 10 requests, 18 synthetic Examples, 20 empty credential/state slots,
   the production origin and confirm_paid_request=false. Importing/forking needs
   no KlearData request; do not enable a paid send for this check.
5. Reopen the public links while signed out. Record observed results and remaining
   gaps in a dated acceptance receipt, including source version/commit.

Existing forks can retain an older package. Before replacing a used private copy,
save its full responses and original keys/bindings so pending tasks remain recoverable.

## Privacy, source and validation

The API Key is copied into request-local auth only after validation and is not
written into scripts or response Examples. Bindings contain original query/note
inputs and keys, so a used environment can still contain private material. Never
commit or publish an environment populated during use; start from the blank
tracked template when distributing the package.

GitHub's `postman/` directory is the maintained source. The public workspace
distributes the Collection and blank environment imported from these files.
Update this source first, then refresh and verify the public copy; avoid
independently maintaining two versions.

`npm test` validates defaults, recipe consistency, original-key replay, pending
and failure handling, credential/origin guards, and no extra scripted calls
without sending API traffic. Local acceptance also uses the official Collection
schema/SDK and Postman Runtime with synthetic transport responses and external
network disabled. See the [acceptance record](../docs/acceptance/postman-2026-12-30.md).
The initial checks used synthetic HTTP. The same record now also documents a
local Postman desktop comments-v1 call, original-key replay and saved-result GET
in KlearData production. The [API Key follow-up](../docs/acceptance/postman-2026-12-31.md)
records desktop search/detail, their original-key replays, and signed-out browser
readback of the earlier four-request starter. The [four-platform receipt](../docs/acceptance/postman-social-2026-12-31.md)
records package 1.1.0 import, a Personal Workspace Fork, blank environment setup,
and signed-out access to all 10 requests and 9 synthetic Examples. Sending
requests from the web app and completing OAuth inside Postman remain untested.

[Search reference](https://docs.kleardata.ai/capabilities/native-http%3Asocial.xhs.note.search.v2) · [Detail reference](https://docs.kleardata.ai/capabilities/native-http%3Asocial.xhs.note.detail.v2) · [Comments reference](https://docs.kleardata.ai/capabilities/native-http%3Asocial.xhs.note.comments) · [Troubleshooting](../docs/troubleshooting.md)
