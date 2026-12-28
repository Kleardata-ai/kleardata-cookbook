# 获取小红书笔记评论

[English](README.md) · [运行与恢复](../README.zh-CN.md) · [完整流程](../keyword_to_comments/README.zh-CN.md)

**2026-12-28 已通过 KlearData 生产 Python / Node.js 真实验收。**
详见[验收回执](../../../docs/acceptance/xiaohongshu-2026-12-28.md)。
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

## 预算、分页与恢复

`max_credits: 8` 是本次上限，不承诺单价。每个请求或页面分别确认预算，合法空页也可能收费。
两种代码客户端均不自动重试、轮询、跟随重定向、翻页或切换服务；退出码 0 表示 HTTP 200
元数据通过检查，1 表示拒绝，2 表示待完成或结果未知。cURL 有自己的退出码，HTTP 202 仍需读取原结果。

原 ID 的 GET 读取与完整 `meta.next_input` 续页方法见[共用恢复指南](../README.zh-CN.md)。
新页面需要新键与预算。保留完整 JSON；本配方不证明平台数据完整覆盖。
