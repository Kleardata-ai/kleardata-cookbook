# Xiaohongshu comments case: bilingual local acceptance — 2027-01-02

[Cookbook](../../README.md) · [English case](../../examples/xiaohongshu/comments_to_insights/README.md) · [中文案例](../../examples/xiaohongshu/comments_to_insights/README.zh-CN.md)

The existing standard-library CSV exporter and analysis preparation recipe were
run for two synthetic inputs. The original response.example.json remains Chinese;
response.example.en.json is its English localization with the same IDs and row
structure. These are fictional fixtures, not live API translations or user data.
No business Python implementation, endpoint contract or billing behavior changed.

## Files and results

Each language has an exact exported comments.example CSV, an analysis.example JSON,
a matching authored Markdown report and a result PNG linked from its README.
The image summarizes real local output files and authored findings; it is not an
API-client or AI-model screenshot. Reports are references, not model acceptance.

| Coverage | Count |
| --- | --- |
| Source / CSV rows | 13 |
| Distinct comment IDs in one note | 12 |
| Identical repeat of synthetic-c03 | 1 |
| Unique IDs with text | 10 |
| Missing bodies | 2 |
| Substantive comments used in the reference report | 9 |
| Link request retained outside findings | 1 |

The ledgers reconcile independently: 13 = 12 + 1 and 12 = 9 + 1 + 2.
Nine quote footnotes in each report exactly match its own language's source.
Self-reports and two purchase questions stay separate; comments are not unique
users or verified purchases. A reported reply count is not downloaded reply text.
The exercise covers one saved top-level page, without additional pages or replies.

## Verification

- Both README command blocks were executed from the repository root with new
  output directories. CSV and prepared JSON matched the committed examples byte
  for byte; source files stayed unchanged. The CSV retains UTF-8 BOM and CRLF
  produced by the existing standard-library exporter.
- Existing malformed-input, empty-input, conflicting-ID, privacy-field and
  overwrite checks remain in place. The two recipe test files pass 64 tests,
  including bilingual output reproduction and report quote consistency.
- English and Chinese result images are 1280 × 1100 PNG files, matched to the
  corresponding inputs. English synthetic comment bodies contain English text.
- Full repository lint, formatting, Python/Node tests, JSON, Markdown local links
  and shell syntax are checked by Cookbook CI before merge.

## Limits

No credentials, live data requests, paid API calls, additional pages, replies or
external AI calls were used. Historical guest-client observations used the
original Chinese fixture and do not establish acceptance for the English fixture.
Synthetic results do not establish market demand, defect rates or search exposure.
