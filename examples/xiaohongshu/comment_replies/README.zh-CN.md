# 获取一条小红书评论下的回复

[English](README.md) · [运行与恢复](../README.zh-CN.md) · [分页与回复](../pagination_and_replies/README.zh-CN.md)

**离线测试通过，2026-12-28 真实验收阻塞。**
详见[部分验收回执](../../../docs/acceptance/xiaohongshu-pagination-replies-2026-12-28.md)。 入库 JSON 为合成数据。
v1 回复接口与笔记一级评论接口是两个独立操作。

`POST /v1/native/social/xhs/comments/replies` · `social.xhs.comment.replies` ·
[正式文档](https://docs.kleardata.ai/capabilities/native-http%3Asocial.xhs.comment.replies)

## 选择父评论

从已确认的[评论 v1 结果](../note_comments/README.zh-CN.md)中选择有非空 `id` 的评论；
真实验收优先选择 `sub_comment_count` 为正的记录。
保留所属笔记 ID，将该评论的 `id` 填入 `input.comment_id`，两者共同标识一个回复串。
只有笔记 ID 无法标识父评论。

## 请求一页

从仓库根目录完成[共用设置](../README.zh-CN.md)，首次复制请求文件，替换两个占位符并确认显式预算：

```sh
RECIPE=examples/xiaohongshu/comment_replies
cp -n "$RECIPE/request.example.json" "$RECIPE/request.json"
```

按共用指南生成新的 `REQUEST_KEY`，选择一种客户端：

```sh
uv run --frozen python -m examples.xiaohongshu.comment_replies.python.main \
  --input "$RECIPE/request.json" --idempotency-key "$REQUEST_KEY" > "$RECIPE/page1.json"
```

```sh
node "$RECIPE/nodejs/main.mjs" \
  --input "$RECIPE/request.json" --idempotency-key "$REQUEST_KEY" > "$RECIPE/page1.json"
```

cURL 7.76+：

```sh
curl --silent --show-error --fail-with-body --max-time 130 \
  --request POST "$KLEARDATA_BASE_URL/v1/native/social/xhs/comments/replies" \
  --header "Authorization: Bearer $KLEARDATA_API_KEY" \
  --header "Idempotency-Key: $REQUEST_KEY" \
  --header 'Content-Type: application/json' --data-binary @"$RECIPE/request.json" \
  --dump-header "$RECIPE/page1-curl.headers" --output "$RECIPE/page1-curl.json" \
  --write-out '%{stderr}HTTP %{http_code}\n'
```

## 理解结果与继续翻页

合成样例使用 `data.data.comments[]`。保留完整 JSON 与额外回复字段。
现有一级评论 CSV 导出器会拒绝回复响应，不会把回复混成父评论行。

回复的可选分页字段是 **start**，笔记评论则使用 **cursor**。
下一页复制完整 `meta.next_input`，必须保留相同的 `note_id` 与 `comment_id`。
不从业务数据的原始 token 拼造 start，不混用其他回复串的续页输入。
`next_input` 为 null 时结束当前观察到的回复串，具体方法见[有界分页指南](../pagination_and_replies/README.zh-CN.md)。

`max_credits: 8` 只限制一次请求，不承诺单价。新的回复页需新键与单独预算；
重放使用原输入与原键，GET 沿原结果身份读取。
两种客户端均不自动重试、翻页、跟随重定向或切换版本，异常按服务返回的恢复指引处理。
