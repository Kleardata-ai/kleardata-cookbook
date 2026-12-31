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

The expanded source Collection is present in the existing public workspace;
the public blank environment, current-version README/links and signed-out
readback are still pending. The legacy Xiaohongshu Collection remains for its
existing public links. Do not interpret prior desktop/live API acceptance as
new Postman execution coverage.

OAuth authorization inside Postman and paid web-app execution remain outside
this release. No account credentials, private IDs or real responses are published.
