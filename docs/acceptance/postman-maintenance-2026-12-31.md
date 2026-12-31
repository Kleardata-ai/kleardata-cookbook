# Postman package 1.1.1 publication check — 2026-12-31

[English guide](../../postman/README.md) · [中文指南](../../postman/README.zh-CN.md)

Package **1.1.1** keeps the same 10 requests and 9 synthetic Examples. Native
result recovery recognizes the complete `nsearch_` ID independently of a display
label. The three Xiaohongshu synthetic responses now show raw synthetic IDs.
The blank environment is unchanged at **1.1.0**.

Postman **12.34.0** imported the repository JSON into the existing public
workspace. Its Replace operation assigned new Collection IDs. Current links are:

- [Four-platform 1.1.1 Collection](https://www.postman.com/tqt-123-s-team/workspace/kleardata-api-cookbook/collection/1965505-24e45114-aa6a-4dd3-82f9-032a432682d9)
- [Four-request 1.0.1 Collection](https://www.postman.com/tqt-123-s-team/workspace/kleardata-api-cookbook/collection/1965505-9c17d7cf-d4c5-4f40-8251-769e11fc4ae6)
- [Existing blank environment](https://www.postman.com/tqt-123-s-team/kleardata-api-cookbook/environment/1965505-5d231d5c-936a-4cbb-a7e6-eea2f24801ae)

The four-request package retains its earlier request contracts and three
synthetic Examples, with the same result-ID correction. It is maintained only
for the existing four-request workflow; the repository maintains the current
four-platform source.

An Incognito browser with visible **Sign In / Sign Up for Free** controls verified
both Collections, all 12 synthetic response Examples across them, their updated
original-result instructions, and the workspace README identifying 1.1.1.
The two previously published Collection URLs now display **Collection not found**;
the bilingual starter guides and workspace README link the replacements.
Earlier acceptance receipts describe the publication state on their recorded run.

Local verification passed **353 Python tests**, **315 Node.js tests** including
98 Postman cases, Ruff lint/format, JSON/local-link/shell checks, and whitespace
checks. OAuth tests use synthetic metadata; one read of KlearData's public
production OAuth metadata also passed without registration or login.

No business API request, paid Postman feature, credential entry or new charge was
needed for this maintenance. Prior paid acceptance remains in the earlier
receipts. Existing private forks and exports require an explicit update; preserve
their original inputs, keys, bindings and responses before replacing them.
