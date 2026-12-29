# Single-page comment insights acceptance — 2026-12-29

[Cookbook](../../README.md) · [Recipe](../../examples/xiaohongshu/comments_to_insights/) · [中文配方](../../examples/xiaohongshu/comments_to_insights/README.zh-CN.md)

**Passed locally on synthetic data.** This qualifies the preparation workflow and
the authored worked reports. No new live data purchase or external AI-client/model
acceptance is claimed. The branch starts from Cookbook main `5acfaee`; the earlier
draft pagination/replies branch is not included.

## Method sources

The official [social-content case](https://docs.kleardata.ai/agent/cookbook/social_content_analysis)
and [review-analysis case](https://docs.kleardata.ai/agent/cookbook/product_review_analysis)
were read on 2026-12-29, in English and Chinese. The recipe adopts the neck-pillow
scenario, separates self-reported experience from purchase concerns, counts records
with code, and states coverage. Its input remains social comments, with no purchase
verification or claim that it represents e-commerce buyers.

## Executed checks

Both English and Chinese guide command blocks were run from the repository root:
the existing JSON-to-CSV exporter, followed by the new CSV-to-analysis preparer.
The guide commands used Python 3.14.5; tests used Python 3.12.12 through uv 0.9.9.
Existing JavaScript regression tests used Node.js 22.22.3.

| Observation | Result |
| --- | --- |
| Source fixture to CSV | 13 rows, source JSON unchanged |
| Prepared coverage | 12 unique IDs; 1 identical duplicate; 10 with text; 2 without text |
| Analysis scope | 9 substantive comments; 1 link request and 2 missing-text records accounted for separately |
| Theme ID sets counted locally | Fit: 3 experience + 1 concern = 4; heat/care: 2 + 1 = 3; storage/support: 2 + 0 = 2 |
| Original-language report footnotes | 9 exact source quotes in each report; all referenced IDs resolve |
| Repeated guide commands | Rejected existing outputs; their contents remained unchanged |
| Author fields | Excluded from prepared JSON; sentinel names/IDs absent |
| Invalid input | Conflicting duplicate, missing ID, mixed note, malformed row/quoting and ambiguous header rejected |
| Legitimate empty CSV | Explicit zero coverage; missing source arrays remain rejected by the existing exporter |
| Generated-file protection | Analysis inputs and local report filenames ignored; synthetic fixtures/reference reports remain trackable |

These repository checks passed:

```sh
uv run --frozen python -m pytest -q
uv run --frozen ruff check .
uv run --frozen ruff format --check examples tests
npm test
git diff --check
```

Python: **119 passed**, including **15** new preparation and report-integrity cases.
Node.js: **56 passed**. Ruff lint and formatting passed. All **228** local Markdown
targets and **58** shell blocks were checked. The reports' coverage accounting, evidence
categories, recommendations and stated limitations were also reviewed against the
synthetic comments and prompts.

## Limits / 验收边界

This is a local, single-page exercise. The preparation script does not classify
themes or generate a report; the supplied prompt is applied in the reader's chosen
AI client. The included reports are authored examples with checked quotes and counts.
Free text can still contain personal information even after author columns are
omitted, so users must review it before sharing. Model quality, client compatibility,
live retrieval, additional pages and replies are outside this acceptance.

本次验证范围是本地合成输入、准备程序和参考报告；不新增付费调用。
数据准备不自动生成主题或报告，各 AI 客户端表现仍需单独验收。
报告始终说明单页覆盖，区分自述、顾虑与建议，不将样本解释为整体需求或故障率。
