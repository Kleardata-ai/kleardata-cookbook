# 关键词 → 抖音作品清单 → 选中详情 → CSV → 内容选题

[English](README.md) · [Cookbook](../../../README.zh-CN.md) · [设置与恢复](../README.zh-CN.md)

搜索一页、选择一条真实作品读取详情，再在本地导出 CSV 并准备可引用的分析材料。
现有 Python / Node.js 客户端负责取数；本地导出使用 Python 3.12+ 标准库。
[验收记录](../../../docs/acceptance/douyin-content-workflow-2026-12-30.md)覆盖合成数据及已保存的
**KlearData 生产**响应，本轮没有新增采购。

## 无凭据试跑本地完整步骤

从仓库根目录运行，输出目录必须尚不存在：

```sh
WORKFLOW=examples/douyin/keyword_to_video
uv run --frozen python -m examples.douyin.keyword_to_video.python.main \
  --search "$WORKFLOW/search.example.json" \
  --detail "$WORKFLOW/detail.example.json" \
  --keyword '扫地机器人' --output "$WORKFLOW/output-synthetic"
```

合成搜索有四条记录：三个独立作品、一张相关搜索卡片。详情对应其中一个作品。预期输出：

- `output-synthetic/videos.csv`：四行快照，选中作品的详情单列一行；带 UTF-8 BOM、CSV 引号与公式防护。
- `output-synthetic/analysis-input.json`：原描述、可缺失指标、来源请求编号和程序计算的覆盖量；
  不包含作者对象等未选字段。

输出目录已被 Git 忽略。拒绝已有目录，即使目录为空；输入无效不生成输出，写入失败只清理
本次新建的输出。原始 JSON 保持不变，请继续保存：导出只是有限投影，不能替代完整原件。

## 1. 搜索一页并选中精确作品 ID

实际取数先完成 [API Key / OAuth 设置](../../../quickstarts/oauth.zh-CN.md)，选择 Python、
Node.js 或 cURL 执行一次现有[搜索 v1 配方](../video_search/README.zh-CN.md)。
设置 input.keyword 与 content_type: "1"，确认成功后完整保存为
examples/douyin/video_search/page1.json。202、失败或结果未知时先恢复原任务，不继续下一步。

| 付费步骤 | 接口 | 示例上限 |
| --- | --- | --- |
| 一页搜索 | POST /v1/native/social/douyin/videos/search | 17 Credits |
| 选中一条详情 | POST /v1/native/social/douyin/videos/detail | 8 Credits |

最多两个新逻辑请求，合计示例上限 **25 Credits**，不是报价或采购授权；先核对当前价格和权限。
一次采购只选一种客户端；搜索、详情各保留自己的请求体与原键。保存结果读取和以下本地命令
都不追加取数，也不购买下一页。

使用与导出器相同的解析器查看保存结果：

```sh
SEARCH_RESULT=examples/douyin/video_search/page1.json
DETAIL_RESULT=examples/douyin/video_detail/page1.json
KEYWORD='扫地机器人'
python3 - "$SEARCH_RESULT" "$KEYWORD" <<'PY'
import json
import sys
from pathlib import Path
from examples.douyin.keyword_to_video.python.main import read_search

videos, _, coverage = read_search(Path(sys.argv[1]), sys.argv[2])
print(json.dumps({"coverage": coverage, "videos": [
    {"video_id": row["video_id"], "description": row["description"]} for row in videos
]}, ensure_ascii=False, indent=2))
PY
```

从打印的清单中人工选择一条相关作品的字符串 video_id，不查询作者，也不猜测 ID。
明确空列表时停止选择和详情采购；执行本地准备时省略 --detail，即可生成只有表头的 CSV 和零作品材料。

本地解析器支持 data.data.aweme_list[] 及实际观察到的 data.data.data[].aweme_info。
允许另一个候选列表为 null。已观察到的相关搜索卡片（type=6、doc_type=108、related_word_list）
单独计数并排除；未知卡片、多个候选列表、缺失列表或畸形作品均停止处理，不静默丢弃或当作空页。
其他公开结构需先检查，不能直接假定适用。

## 2. 获取选中作品详情

替换下面的 ID，占位符不能直接使用。命令在生成请求前校验 ID 确实来自这份搜索，
只创建新文件，不覆盖已有请求：

```sh
WORKFLOW=examples/douyin/keyword_to_video
VIDEO_ID='<selected exact video_id>'
DETAIL_REQUEST="$WORKFLOW/request.json"
python3 - "$SEARCH_RESULT" "$KEYWORD" "$VIDEO_ID" "$DETAIL_REQUEST" <<'PY'
import json
import sys
from pathlib import Path
from examples.douyin.keyword_to_video.python.main import read_search

videos, _, _ = read_search(Path(sys.argv[1]), sys.argv[2])
if sys.argv[3] not in {row["video_id"] for row in videos}:
    raise SystemExit("Selected ID is not in this saved page; no request created.")
with Path(sys.argv[4]).open("x", encoding="utf-8") as stream:
    json.dump({"input": {"video_id": sys.argv[3]}, "max_credits": 8}, stream)
PY
```

按[共用设置](../README.zh-CN.md)生成新的 DETAIL_REQUEST_KEY，核对预算后只选一种客户端。
如结果文件已存在，先选择新的输出名，因为 shell 重定向会覆盖文件：

```sh
uv run --frozen python -m examples.douyin.video_detail.python.main \
  --input "$DETAIL_REQUEST" --idempotency-key "$DETAIL_REQUEST_KEY" > "$DETAIL_RESULT"
```

```sh
node examples/douyin/video_detail/nodejs/main.mjs \
  --input "$DETAIL_REQUEST" --idempotency-key "$DETAIL_REQUEST_KEY" > "$DETAIL_RESULT"
```

确认成功后才继续。本地准备程序还会校验 data.data.aweme_detail.aweme_id 对应搜索中的作品，
且搜索、详情各有独立请求身份。202 或未知结果沿用原任务、原请求体和原键恢复，不换键绕过。

## 3. 本地导出保存结果

```sh
uv run --frozen python -m examples.douyin.keyword_to_video.python.main \
  --search "$SEARCH_RESULT" --detail "$DETAIL_RESULT" \
  --keyword "$KEYWORD" --output "$WORKFLOW/output-live"
```

生成与合成试跑相同的两个文件，不发 API 请求。若结果返回了 data.params.keyword，程序会
核对它与提供的关键词一致。

| 导出字段 | 含义 |
| --- | --- |
| snapshot / request_id | 搜索或详情，以及对应的原请求编号 |
| video_id / description / share_url | 精确字符串 ID 和可用来源文本 |
| published_at_unix | create_time，Unix 秒；不是采集时间 |
| like_count / comment_count / share_count / collect_count / play_count | 对应来源统计；点赞使用 digg_count |

缺失/null 指标在 CSV 中为空、JSON 中为 null；返回的 0 保留为 0，未必能证明真实曝光。
非整数、布尔值和负数指标会被拒绝。搜索与详情保留独立快照，不相加、不推断增长，
不计算互动率。用电子表格导入时，将 video_id 列指定为**文本**，避免大整数舍入。

## 4. 准备内容选题

将 output-live/analysis-input.json 和[中文提示词](prompt.zh-CN.md)或[英文提示词](prompt.md)
提供给自行选择的 AI 客户端。本程序不登录客户端、不调用模型、不自动生成报告。
审校后的报告保存在已忽略的输出目录。参考作者编写的合成
[中文报告](report.example.zh-CN.md) / [英文报告](report.example.md)。

每项观察引用精确作品 ID、search/detail 快照和原语言描述，把建议与事实分开。
选中详情不是新增独立作品。描述只是发布者表述，不是逐字稿、实测性能、受众偏好或购买行为。
原始 JSON 可能还有本分析未使用的字段；分享前检查文本和 URL 中的私密信息，嵌入标记仅按文本处理。

## 验收边界

已保存的生产样本有 **8 条搜索记录、1 张被排除的相关搜索卡片、7 个独立作品和 1 个选中详情**，
CSV 为 **8 行快照**；原始 JSON 摘要未改变。本次本地处理新增 **0 Credits**，
之前搜索与详情的 17 + 2 Credits 不会被重复采购。

范围仅为一页搜索和一条选中详情，未追加页面、下载或播放媒体。参考报告是合成示例，
引文和覆盖量已核对；真实 AI 模型质量及各客户端表现未在此验收。
