# 获取小红书笔记评论

[English](README.md) · [运行与恢复](../README.zh-CN.md) · [完整流程](../keyword_to_comments/README.zh-CN.md)

**2026-12-28 已通过 KlearData 生产 Python / Node.js 真实验收。**
详见[验收回执](../../../docs/acceptance/xiaohongshu-2026-12-28.md)。
评论续页于 2026-12-29 另行通过验收，步骤见下方“显式继续第二页”。
JSON 样例仍为合成数据，不代表完整业务字段清单。

`POST /v1/native/social/xhs/notes/comments` · `social.xhs.note.comments` · [API reference](https://docs.kleardata.ai/capabilities/native-http%3Asocial.xhs.note.comments)

## 输入与预期结果

替换 `input.note_id` 为选中的笔记 ID，本次只获取一页一级评论。
评论下的回复属于独立能力，本配方不请求。
合成响应使用 `data.data.comments[]`，正文、作者、计数和时间等字段可能缺失或为 null，
额外字段与完整正文均保留。空数组可以合法；数组缺失或 null 不能证明零评论。

确认并保存成功结果后，用[评论转 CSV](../comments_to_csv/README.zh-CN.md)本地导出，
读取明确的评论数组，不再请求下一页。

## 执行一次请求

先阅读[共用设置与恢复](../README.zh-CN.md)，以下命令均在**仓库根目录**运行。

首次复制输入文件，替换必填占位符并确认显式预算；恢复时保留已有请求及原键。

```sh
RECIPE=examples/xiaohongshu/note_comments
cp -n "$RECIPE/request.example.json" "$RECIPE/request.json"
```

新请求按共用指南生成 `REQUEST_KEY`，选择**一种**客户端；恢复时沿用原键。

Python 3.12+:

```sh
uv run --frozen python -m examples.xiaohongshu.note_comments.python.main \
  --input "$RECIPE/request.json" --idempotency-key "$REQUEST_KEY" > "$RECIPE/page1.json"
```

Node.js 22+:

```sh
node "$RECIPE/nodejs/main.mjs" \
  --input "$RECIPE/request.json" --idempotency-key "$REQUEST_KEY" > "$RECIPE/page1.json"
```

也可用 cURL 7.76+：

```sh
curl --silent --show-error --fail-with-body --max-time 130 \
  --request POST "$KLEARDATA_BASE_URL/v1/native/social/xhs/notes/comments" \
  --header "Authorization: Bearer $KLEARDATA_API_KEY" \
  --header "Idempotency-Key: $REQUEST_KEY" \
  --header 'Content-Type: application/json' --data-binary @"$RECIPE/request.json" \
  --dump-header "$RECIPE/page1-curl.headers" --output "$RECIPE/page1-curl.json" \
  --write-out '%{stderr}HTTP %{http_code}\n'
```

## 显式继续第二页

**2026-12-29 已通过评论 v1 第二页真实验收。** 详见
[本次回执](../../../docs/acceptance/xiaohongshu-comments-pagination-2026-12-29.md)。
每次调用仍只读取一页。本练习最多两个新逻辑请求，每次上限 8 Credits，
合计上限 **16 Credits**；以当前价格为准，本次观察每个成功页扣费 5 Credits。

只从已确认成功的 `page1.json` 继续。`meta.next_input` 为 null 时停止；否则把
**整个对象**复制为下一次 `input`，保留字段名、笔记身份、不透明 cursor 和筛选条件。
继续使用上文的公开 POST/JSON 契约，不改名返回字段，也不从 `data.data.cursor`
或 `has_more` 自行拼接输入。本次第二页原样保留返回的 `sort: "default"`。

选择**一种**本地准备命令；不发 HTTP，且拒绝覆盖已有 `next-request.json`：

Python：

```sh
python3 - <<'PY'
import json
from pathlib import Path

page = json.loads(Path("examples/xiaohongshu/note_comments/page1.json").read_text())
meta = page.get("meta") if isinstance(page, dict) else None
following = meta.get("next_input") if isinstance(meta, dict) else None
if (not isinstance(meta, dict) or meta.get("api_name") != "social.xhs.note.comments"
        or "error" in page or not isinstance(following, dict) or not following):
    raise SystemExit("No validated comments next input; stopped.")
with Path("examples/xiaohongshu/note_comments/next-request.json").open("x") as output:
    json.dump({"input": following, "max_credits": 8}, output, ensure_ascii=False, indent=2)
    output.write("\n")
PY
```

Node.js：

```sh
node --input-type=module - <<'JS'
import { readFileSync, writeFileSync } from 'node:fs';

const page = JSON.parse(readFileSync('examples/xiaohongshu/note_comments/page1.json', 'utf8'));
const following = page?.meta?.next_input;
if (page?.error || page?.meta?.api_name !== 'social.xhs.note.comments'
    || !following || typeof following !== 'object' || Array.isArray(following)
    || Object.keys(following).length === 0) {
  throw new Error('No validated comments next input; stopped.');
}
writeFileSync('examples/xiaohongshu/note_comments/next-request.json',
  JSON.stringify({ input: following, max_credits: 8 }, null, 2) + '\n', { flag: 'wx' });
JS
```

按[共用设置](../README.zh-CN.md)为新页面单独生成 `NEXT_REQUEST_KEY`。
下方选择一种客户端，恢复该页时保留原键和请求体。`page2.json` 已有有用内容时，
先选择新的输出文件名：

```sh
RECIPE=examples/xiaohongshu/note_comments
uv run --frozen python -m examples.xiaohongshu.note_comments.python.main \
  --input "$RECIPE/next-request.json" --idempotency-key "$NEXT_REQUEST_KEY" > "$RECIPE/page2.json"
```

```sh
RECIPE=examples/xiaohongshu/note_comments
node "$RECIPE/nodejs/main.mjs" \
  --input "$RECIPE/next-request.json" --idempotency-key "$NEXT_REQUEST_KEY" > "$RECIPE/page2.json"
```

待完成或结果未知时停止，先恢复原任务。错误响应或缺失评论数组不能当作正常空页。
不要为同一页给两种客户端分别生成新键，造成重复购买。

确认第二页成功后，本地导出 CSV：

```sh
python3 -m examples.xiaohongshu.comments_to_csv.python.main \
  --input examples/xiaohongshu/note_comments/page2.json \
  --output examples/xiaohongshu/comments_to_csv/comments-page2.csv
```

本次首屏、第二页各 15 条，第二页新增 15 个 ID、与首屏无重复；结果读取与跨语言同键
重放一致，CSV 为 15 行。独立执行之间的排序可能变化，这些数字不是固定页大小承诺。
本练习不继续第三页，也不请求评论回复。

## 预算、分页与恢复

`max_credits: 8` 是本次上限，不承诺单价。每个请求或页面分别确认预算，合法空页也可能收费。
两种代码客户端均不自动重试、轮询、跟随重定向、翻页或切换服务；退出码 0 表示 HTTP 200
元数据通过检查，1 表示拒绝，2 表示待完成或结果未知。cURL 有自己的退出码，HTTP 202 仍需读取原结果。

原 ID 的 GET 读取与完整 `meta.next_input` 续页方法见[共用恢复指南](../README.zh-CN.md)。
新页面需要新键与预算。保留完整 JSON；本配方不证明平台数据完整覆盖。
