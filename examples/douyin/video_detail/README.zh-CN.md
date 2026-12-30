# 读取一条抖音视频详情

[English](README.md) · [设置与恢复](../README.zh-CN.md) · [关键词流程](../keyword_to_video/README.zh-CN.md)

最新：[2026-12-30 KlearData 生产真实验收](../../../docs/acceptance/social-oauth-live-2026-12-30.md)。

**2026-12-30 已通过 KlearData 生产真实验收，见上方回执。** 本次未新增付费调用，入库 ID、正文、统计和 URL 均为合成内容。
详见[验证范围](../../../docs/acceptance/douyin-offline-2026-12-29.md)。

`POST /v1/native/social/douyin/videos/detail` · `social.douyin.video.detail` · [正式接口说明](https://docs.kleardata.ai/zh/capabilities/native-http%3Asocial.douyin.video.detail)
契约核对日期：2026-12-29。

## 输入与预期结果

把 input.video_id 替换为已确认搜索结果或完整视频 URL 中的精确 ID。
ID 是 1–64 位的字母、数字、下划线或连字符字符串，不能传完整/短链接；
示例会在发送前拒绝 URL 和非法 ID。

合成响应演示 data.data.aweme_detail，包含 aweme_id、desc、时间、统计和分享地址。
这些仅是可选业务字段示意，不代表完整结构。核对返回 aweme_id 与选定值一致；
缺失或不同则停止，不凭标题推定同一视频。

保留完整 JSON 及额外字段。统计数字不能证明销量、购买意愿或验证过的使用体验。
详情不是视频逐字稿或评论；本例只取元数据，不下载媒体、不转写、不请求评论，
也不补写缺失内容。

## 执行一次请求

需要 Python 3.12+ 或 Node.js 22+、具有接口权限的 API Key，并完成[共用设置](../README.zh-CN.md)。
从仓库根目录运行，首次复制请求，替换必填占位符并确认显式费用上限：

```sh
RECIPE=examples/douyin/video_detail
cp -n "$RECIPE/request.example.json" "$RECIPE/request.json"
```

按设置指南为新逻辑请求生成 REQUEST_KEY。下方语言客户端和 cURL 只选一种，
不要为尝试不同客户端重复购买相同结果。page1.json 已存在时先选新文件名，`>` 会覆盖原文件。

Python：

```sh
uv run --frozen python -m examples.douyin.video_detail.python.main \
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
  --request POST "$KLEARDATA_BASE_URL/v1/native/social/douyin/videos/detail" \
  --header "Authorization: Bearer $KLEARDATA_API_KEY" \
  --header "Idempotency-Key: $REQUEST_KEY" \
  --header 'Content-Type: application/json' --data-binary @"$RECIPE/request.json" \
  --dump-header "$RECIPE/page1-curl.headers" --output "$RECIPE/page1-curl.json" \
  --write-out '%{stderr}HTTP %{http_code}\n'
```

## 预算与恢复

max_credits: 8 只是本次上限，不承诺单价，也不代表采购授权。先核对当前价格和权限；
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
