# Four-platform Postman starter acceptance — 2026-12-31

[English guide](../../postman/README.md) · [中文指南](../../postman/README.zh-CN.md)

Package **1.1.0** extends the existing starter to 10 requests: nine separately
confirmed paid operations and one original-result GET. The six new operations
reuse the existing Douyin, Kuaishou and WeChat Channels request/response fixtures.
Examples are synthetic; no KlearData API request or new charge is needed for
import, Fork or public readback acceptance.

## Offline verification

Local checks passed: **340 Python tests**, **299 Node.js tests**, including
**95 Postman cases**; Ruff lint/format and 124 tracked Markdown/JSON checks passed.
No Python source was added or changed.

The parameterized Node.js checks cover all nine recipe contracts, required
inputs, one-shot approval, isolated original-key bindings, valid empty results,
operation/cap verification, saved-result identity and no extra scripted calls.
WeChat Channels additionally rejects nicknames, doc_id as object_id, invalid raw
mode and malformed cursors/nonces before attaching a credential.

The Postman detail starter uses numeric-string object_id; alternative references
remain in the linked Python/Node.js recipe. This is not global Channels search.
The shared Python modules use Ruff Google docstrings and annotations; this
release changes JSON, JavaScript tests and documentation only.

## Distribution verification

Postman **12.34.0** imported the expanded Collection with all 10 requests visible.
A new Fork was then created in the existing **Personal Workspace**. Its 10 requests
were visible; the fresh 22-variable environment was imported and selected, with
20 credential/request-state slots blank, production origin fixed and paid
confirmation false. Source auto-pull and watch were disabled for the test Fork.
An earlier temporary empty Fork was moved to recoverable trash.

The expanded source Collection and fresh blank environment are published in
the existing [public workspace](https://www.postman.com/tqt-123-s-team/workspace/kleardata-api-cookbook):

- [Package 1.1.0 Collection](https://www.postman.com/tqt-123-s-team/kleardata-api-cookbook/collection/1965505-61645ff6-e2d1-4e61-851a-0dcc1dd99a04)
- [Blank 1.1.0 environment](https://www.postman.com/tqt-123-s-team/kleardata-api-cookbook/environment/1965505-5d231d5c-936a-4cbb-a7e6-eea2f24801ae)

The workspace README identifies package **1.1.0**, acceptance date **2026-12-31**,
and source commit [db1eb27](https://github.com/Kleardata-ai/kleardata-cookbook/tree/db1eb27a1889b8808ada5c0b0f9a3d2d0c76e723/postman).
That commit contains the distributed Collection and environment JSON; the later
follow-up updates publication links and this receipt only. The legacy Xiaohongshu
Collection/environment remain available for their existing public links.

An Incognito browser with visible **Sign In / Sign Up for Free** controls verified
the workspace README, all **10 request entries** and **9 synthetic Example entries**.
The public environment matched the template: **20 credential/request-state slots
were empty**, base_url was https://api.kleardata.ai, and confirm_paid_request was
false. No Postman paid plan or trial was enabled for these steps; no KlearData
API request or charge was added. Bilingual starter guides now link this version.

These are import, Fork, configuration and public-readback observations. They do
not establish new live execution coverage for the six added Postman requests;
the existing [social API acceptance](social-oauth-live-2026-12-30.md) used its
separately documented client and authorization.

OAuth authorization inside Postman and paid web-app execution remain outside
this release. No account credentials, private IDs or real responses are published.
