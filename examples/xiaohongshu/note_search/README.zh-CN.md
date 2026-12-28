# 按关键词搜索小红书笔记

[English](README.md) · [运行与恢复](../README.zh-CN.md) · [完整流程](../keyword_to_comments/README.zh-CN.md)

**离线测试通过，真实调用待验收。** 2026-12-28 已核对 KlearData 生产公开契约，JSON 样例为合成数据。

`POST /v1/native/social/xhs/notes/search` · `social.xhs.note.search` · [API reference](https://docs.kleardata.ai/capabilities/native-http%3Asocial.xhs.note.search)

## 输入与预期结果

替换请求文件的 `input.query`。样例显式使用第 1 页、`sort_type=general`，
`note_type` 与 `note_time` 均为空字符串，表示不限类型与时间。
省略后两者时，正式文档保留普通笔记、过去一周的默认范围。
使用正式发布的取值；schema 接受不证明搜索召回或排序质量。

合成响应的笔记位于 `data.data.items[]`，标识为 `item.note.id`。
不同条目的类型可能不同，也可能缺失 note 或字段为 null。
只选择实际笔记记录的非空 ID 继续详情或评论；合法空搜索结果时停止，不猜测后续输入。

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
  --request POST "$KLEARDATA_BASE_URL/v1/native/social/xhs/notes/search" \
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
