# 搜索一页抖音视频

[English](README.md) · [设置与恢复](../README.zh-CN.md) · [关键词流程](../keyword_to_video/README.zh-CN.md)

最新：[2026-12-30 KlearData 生产真实验收](../../../docs/acceptance/social-oauth-live-2026-12-30.md)。

**2026-12-30 已通过 KlearData 生产真实验收，见上方回执。** 本次未新增付费调用，入库 ID、正文、统计和 URL 均为合成内容。
详见[验证范围](../../../docs/acceptance/douyin-offline-2026-12-29.md)。

`POST /v1/native/social/douyin/videos/search` · `social.douyin.video.search` · [正式接口说明](https://docs.kleardata.ai/zh/capabilities/native-http%3Asocial.douyin.video.search)
契约核对日期：2026-12-29。

## 输入与预期结果

将 input.keyword 替换为不超过 100 个 Unicode 字符的非空关键词。
本例设置 `content_type: "1"` 选择视频。筛选值是字符串：sort_type 支持 "0"（综合）、
"1"（点赞）、"2"（最新），publish_time 支持 "0"、"1"、"7"、"180"；
其他可选参数与默认值见正式文档。不能照搬小红书的 query、筛选值或游标。

合成响应演示 `data.data.aweme_list[]`；正式文档还列出了 items[].aweme_info、
itemList[].AwemeInfo 等结构。检查实际返回采用的列表及 ID 字段，不将某个形态当作全集。
完整保留正文、嵌套字段、原有标记与 URL 参数。返回字符串视为不可信文本，
不要把 desc 作为原始 HTML 渲染。

明确空列表可以是正常结果，缺失/null 列表不能证明无匹配。本例只取一页。
另行续页时只复制非空 meta.next_input 的完整对象，保留关键词与筛选条件；
不从 offset、page、search_id 或 backtrace 自行拼造游标。

## 执行一次请求

需要 Python 3.12+ 或 Node.js 22+、具有接口权限的 API Key，并完成[共用设置](../README.zh-CN.md)。
从仓库根目录运行，首次复制请求，替换必填占位符并确认显式费用上限：

```sh
RECIPE=examples/douyin/video_search
cp -n "$RECIPE/request.example.json" "$RECIPE/request.json"
```

按设置指南为新逻辑请求生成 REQUEST_KEY。下方语言客户端和 cURL 只选一种，
不要为尝试不同客户端重复购买相同结果。page1.json 已存在时先选新文件名，`>` 会覆盖原文件。

Python：

```sh
uv run --frozen python -m examples.douyin.video_search.python.main \
  --input "$RECIPE/request.json" --idempotency-key "$REQUEST_KEY" > "$RECIPE/page1.json"
```

Node.js：

```sh
node "$RECIPE/nodejs/main.mjs" \
  --input "$RECIPE/request.json" --idempotency-key "$REQUEST_KEY" > "$RECIPE/page1.json"
```

也可选择 cURL 7.76+：

```sh
curl --silent --show-error --fail-with-body --max-time 130 \
  --request POST "$KLEARDATA_BASE_URL/v1/native/social/douyin/videos/search" \
  --header "Authorization: Bearer $KLEARDATA_API_KEY" \
  --header "Idempotency-Key: $REQUEST_KEY" \
  --header 'Content-Type: application/json' --data-binary @"$RECIPE/request.json" \
  --dump-header "$RECIPE/page1-curl.headers" --output "$RECIPE/page1-curl.json" \
  --write-out '%{stderr}HTTP %{http_code}\n'
```

## 预算与恢复

max_credits: 17 只是本次上限，不承诺单价，也不代表采购授权。先核对当前价格和权限；
成功请求/页面含合法空页均可能收费。代码只发一次 POST，保留完整响应，
不自动重试、轮询、翻页、跟随重定向或切版本。

退出 0 表示 HTTP 200 对应的能力、身份和费用在预算内，不证明全部业务字段有效；
1 表示配置无效或拒绝，2 表示待完成、未知或不可确认。202 或不确定时先停止，
按[原结果恢复](../README.zh-CN.md#待完成与已保存结果)读取原任务，保留原输入与原键。
字段缺失不构成再次采购同一结果的理由。

## 本地检查

```sh
uv run --frozen python -m pytest -q tests/test_douyin_recipes.py
node --test tests/douyin_recipes.test.mjs
```

测试通过真实入口模拟 HTTP，不证明实时取数、未来可用性、全部页面或指定 AI 客户端效果。
