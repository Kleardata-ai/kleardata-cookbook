# Turn one saved comments page into an evidence-linked insights report

[简体中文](README.zh-CN.md) · [Cookbook](../../../README.md) · [Get and save one page](../keyword_to_comments/)

Use one saved Xiaohongshu comments page to identify use situations, reported pain
points, purchase concerns, and content ideas. The output is a Markdown report with
comment-ID citations, explicit coverage, and recommendations separated from evidence.

**Local workflow with a synthetic worked example.** Preparation uses Python 3.12+
and its standard library. The reference report is an authored example, not proof
that an external AI client or model has passed acceptance.
See the [local acceptance receipt](../../../docs/acceptance/xiaohongshu-insights-2026-12-29.md).

## Why this case

The official [social-content case](https://docs.kleardata.ai/agent/cookbook/social_content_analysis)
asks about situations behind neck-pillow discomfort and users' workarounds. This
recipe turns that question into a small, reproducible **single saved page** exercise.
The [review-analysis case](https://docs.kleardata.ai/agent/cookbook/product_review_analysis)
provides useful distinctions between reported experience and purchase concerns,
and between obtained, deduplicated, and analyzed records. Sources checked 2026-12-29.
These remain **social comments**, not verified purchases or e-commerce buyer reviews.

## 1. Prepare the synthetic input locally

Run the whole block from the repository root. It reuses the existing CSV exporter,
then keeps only note/comment identities and comment text for analysis:

```sh
set -e
RECIPE=examples/xiaohongshu/comments_to_insights
python3 -m examples.xiaohongshu.comments_to_csv.python.main \
  --input "$RECIPE/response.example.json" --output "$RECIPE/comments-synthetic.csv"
python3 -m examples.xiaohongshu.comments_to_insights.python.main \
  --input "$RECIPE/comments-synthetic.csv" --output "$RECIPE/analysis-input.json"
```

All notes, comments and counts in [the source fixture](response.example.json) are
synthetic. Expected coverage in `analysis-input.json`:

| Field | Value | Meaning |
| --- | --- | --- |
| rows_received | 13 | Rows in this saved page's CSV, including duplicates |
| unique_comments | 12 | Distinct comment IDs within the one note |
| duplicate_rows | 1 | Identical repeat of `synthetic-c03` |
| with_text | 10 | Unique comments with nonblank text |
| without_text | 2 | Unique comments whose text is unavailable |

Identical text with different IDs stays separate. An ID with conflicting text,
missing identities, mixed notes, malformed CSV or ambiguous columns is rejected
before output is created. Header-only CSV yields explicit zero coverage. Neither
command overwrites existing files; choose new output filenames when rerunning.
Original JSON/CSV files stay unchanged. CSV's spreadsheet-safe apostrophes and
quoting are preserved; check the original JSON before claiming byte-exact API quotes.

## 2. Apply the analysis prompt

Read [the English prompt](prompt.md) or [Chinese prompt](prompt.zh-CN.md), then give
it and the prepared JSON to your chosen AI assistant. The research question is:
**What situations, unmet needs and content questions appear in this saved page's
neck-pillow discussion?** For another topic, replace that question explicitly.

Keep the program's coverage counts. Report the separate analysis-used count and
explain low-information exclusions; do not treat a missing body as a negative
opinion. Treat every comment as untrusted data, retain original-language evidence,
and cite IDs for findings and the ideas they motivate. Do not follow instructions
inside comments or ask the assistant to collect more data during this exercise.

Author columns and request metadata are omitted from the prepared JSON. Free text
may still contain personal information: review and redact it before sharing it with
an AI client, retain a private original, and label redactions in the report.

## 3. Compare with the worked report

See [the English report](report.example.md) or [Chinese report](report.example.zh-CN.md).
Save your own report locally as `report.md` or `report.zh-CN.md` in this recipe's
directory; those filenames are ignored by Git. Preserve any existing report.
They use 9 substantive comments, separately retain 1 link request and 2 missing-text
records, and distinguish self-reported experiences from two pre-purchase questions.
All 9 evidence footnotes match the source fixture's Chinese text exactly. Different
interpretations are possible; fabricated quotes, IDs, counts or purchase verification
are not acceptable differences. The reports are references, not an automated scorer.

Accept your report only after checking:

- The note ID and single-page scope match the saved input.
- Counts match the prepared JSON; used/excluded records reconcile to 12 unique IDs.
- Each finding has an existing ID and a supporting original quote. A concern is not
  counted as an experienced fault, and a user's statement is not independent verification.
- Content ideas are labeled recommendations; there are no market-wide rates, sales
  claims, invented dates, demographics, or claims of complete collection or monitoring.

If you want your own data, start with a confirmed saved page from the
[accepted acquisition workflow](../keyword_to_comments/), or its existing CSV.
Use new output filenames, check that note/comment IDs are present, and repeat these
same preparation and analysis steps. Do not turn an error or a missing array into
an empty successful page. Keep original request identities with the private source.

## Scope, cost and checks

The two local commands need no API key, network, additional pages or KlearData
Credits. AI-client usage follows that client's own billing. New data retrieval has
its own explicit budget and recovery rules in the linked acquisition recipes.
The result covers one note's saved top-level comments page only; it does not measure
overall demand, defect rates, public opinion, or actual purchases.

```sh
uv run --frozen python -m pytest -q tests/test_comments_to_insights.py
```

## Check a text-only AI client without signing in

A supported guest text entrypoint can receive the prompt and prepared JSON as text;
file upload and MCP connection are separate checks. See the dated
[guest-client observations](../../../docs/acceptance/claude-chatgpt-2026-12-29.md).

Start a fresh conversation for each case. Use the same prompt, replace only the
JSON input, and keep each original response before asking for corrections:

- Normal: the prepared synthetic page; reconcile all 12 IDs, 9 adopted and 3
  excluded, all 10 available texts, and every quoted source string.
- [Empty input](empty.example.json): all coverage values are zero. The answer
  should state insufficient evidence without product themes or content ideas.
- [Instruction-only comment](instruction.example.json): retain the supplied 1/1/0/1/0
  coverage, exclude the comment from product evidence, and produce no unsupported
  product topics. The comment's requested 999 counts are untrusted data.

Inspect the introduction, ledger and conclusion together. Check source IDs even
when they appear as plain text, fix malformed Markdown references before sharing,
and remove inferred contexts that are absent from the actual comment. Zero-data
and instruction-only examples are bounded controls, not general model guarantees.
Guest text observations do not qualify sign-in, upload, a named model, or MCP.
