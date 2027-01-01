# Five-minute local demo — no API key

[中文](offline.zh-CN.md) · [Cookbook](../README.md) · [Troubleshooting](../docs/troubleshooting.md)

Prepare a video CSV and citable analysis material from the committed synthetic
English fixtures. The Chinese guide uses the original Chinese synthetic fixtures;
only demo text differs. Live API content is never translated by these scripts.
You need Python 3.12+ and a macOS/Linux shell. The demo itself uses only
the standard library; no account, API Key, OAuth login, pip install or uv sync is
required.

## Get the complete repository

Download and extract the repository, or clone it. Cloning downloads source code;
it does not call a data API. Skip this step if you already have the checkout:

```sh
git clone https://github.com/Kleardata-ai/kleardata-cookbook.git
cd kleardata-cookbook
python3 --version
```

Run from the repository root so Python can import `examples/`. If `python3`
reports a version below 3.12 or is missing, install a supported Python first.

## Run the local demo

```sh
DEMO_DIR="$(mktemp -d)"
python3 -m examples.douyin.keyword_to_video.python.main \
  --search examples/douyin/keyword_to_video/search.example.en.json \
  --detail examples/douyin/keyword_to_video/detail.example.en.json \
  --keyword 'robot vacuum' --output "$DEMO_DIR/results"
printf '%s\n' "$DEMO_DIR/results"
```

The script prints a coverage summary; the final line is the output directory.
`mktemp` chooses a new parent each time, so rerunning does not replace an earlier
export. Keep the printed path and copy wanted outputs before temporary storage
is cleaned by your OS.

| File | Expected result |
| --- | --- |
| `videos.csv` | UTF-8 BOM; 4 data rows plus a header; search/detail snapshots stay separate |
| `analysis-input.json` | Exact synthetic descriptions, nullable counters, source identities and coverage |

| Coverage field | Expected value |
| --- | --- |
| search_records | 4 |
| excluded_related_search_cards | 1 |
| unique_videos | 3 |
| selected_details | 1 |
| snapshot_rows | 4 |
| search_with_description / search_without_description | 2 / 1 |

The related-search card is counted separately. The selected detail does not add
a fourth unique video. Missing counters remain blank in CSV and null in JSON;
a returned zero stays zero. Recorded Credits in the synthetic JSON are fixture
metadata, not charges made by this local command. Original fixtures are unchanged.

If the command fails, retain the error and check the
[local setup and recovery index](../docs/troubleshooting.md). Do not replace an
input with guessed live data to make the demo pass.

## Continue from the files

The [complete Douyin workflow](../examples/douyin/keyword_to_video/) explains the
fields, budgets and real-data selection steps. Use its
[English prompt](../examples/douyin/keyword_to_video/prompt.md) or
[Chinese prompt](../examples/douyin/keyword_to_video/prompt.zh-CN.md) with the
prepared JSON. The [reference report](../examples/douyin/keyword_to_video/report.example.md)
is an authored synthetic example; this command does not invoke an AI model.

When ready for real data, choose [API Key or OAuth](oauth.md), then follow the
[REST quickstart](rest.md) with an explicit request budget. The local demo does
not grant account permissions or authorize a paid call.
