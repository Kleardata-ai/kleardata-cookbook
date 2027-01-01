# English and Chinese synthetic examples — 2027-01-01

[English README](../../README.md) · [中文 README](../../README.zh-CN.md)

The English offline demo uses `search.example.en.json`, `detail.example.en.json`
and keyword `robot vacuum`. Its descriptions, generated CSV/JSON, reference report
and screenshot are English. The Chinese entry retains the original fixtures and
Chinese screenshot. Both produce three unique videos, four snapshot rows and one
selected detail. Identifiers, numeric values, nulls and API metadata are unchanged.
Live responses retain their original language; no runtime translation was added.

Postman package **1.2.0** keeps the same 10 requests, safety scripts and blank
environment. Each of the nine paid requests has two saved synthetic Examples,
**18 in total**: English first and Chinese second. English response fixtures live
beside their original Chinese counterparts. The blank environment remains 1.1.0.

The current [bilingual Collection](https://www.postman.com/tqt-123-s-team/kleardata-api-cookbook/collection/6valuf4/kleardata-social-media-starter-english-chinese)
was imported as a copy in Postman 12.42.3, preserving earlier Collection URLs.
The workspace README and setup guides identify the new version. An Incognito
browser verified all nine English and nine Chinese Example entries, the updated
workspace README, and both search-response bodies against the tracked fixtures.
The English screenshot has no Chinese display text. The Chinese guide shows the
actual Chinese Example without translating Postman's own interface.

Local acceptance reran the documented English offline command and passed 355
Python tests, 315 Node.js tests, Ruff lint/format and document checks. Tests check
both languages, exact reference-report quotations, missing values versus zero,
and the original credential, idempotency and spending guards. The live request
routes, safety scripts and environment values are unchanged.

No business API request, credential entry, paid Postman feature or new charge was
needed. Existing forks and exports retain earlier content until explicitly
updated. Preserve original inputs, keys, bindings and responses before replacing
a used private copy.
