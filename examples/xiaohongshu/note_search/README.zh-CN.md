# 按关键词搜索小红书笔记

[English](README.md) · [运行与恢复](../README.zh-CN.md) · [完整流程](../keyword_to_comments/README.zh-CN.md)

**2026-12-28 已通过 KlearData 生产 Python / Node.js 真实验收。**
详见[验收回执](../../../docs/acceptance/xiaohongshu-2026-12-28.md)。
JSON 样例仍为合成数据，不代表完整业务字段清单。

`POST /v2/native/social/xhs/notes/search` · `social.xhs.note.search.v2` · [API reference](https://docs.kleardata.ai/capabilities/native-http%3Asocial.xhs.note.search.v2)

## 输入与预期结果

替换请求文件的 `input.query`。样例只设置第 1 页，不传可选筛选。
v2 是独立契约，使用该版本的正式筛选取值和完整 `meta.next_input`，不复用 v1 游标，也不假定 v1 默认筛选仍适用。

合成传输样例使用 `data.data.items[]`，笔记标识为 `item.note.id`。条目可能不是笔记或存在缺失字段，
只选择确有非空 ID 的笔记；合法空搜索时结束流程。v2 公开契约当前未提供已验证的响应样例，
此合成结构不代表完整业务 schema 或线上可用性。

## 执行一次请求

先阅读[共用设置与恢复](../README.zh-CN.md)，以下命令均在**仓库根目录**运行。

首次复制输入文件，替换必填占位符并确认显式预算；恢复时保留已有请求及原键。

```sh
RECIPE=examples/xiaohongshu/note_search
cp -n "$RECIPE/request.example.json" "$RECIPE/request.json"
```

新请求按共用指南生成 `REQUEST_KEY`，选择**一种**客户端；恢复时沿用原键。

Python 3.12+:

```sh
uv run --frozen python -m examples.xiaohongshu.note_search.python.main \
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
  --request POST "$KLEARDATA_BASE_URL/v2/native/social/xhs/notes/search" \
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
