# 使用 v2 读取快手作品详情

[English](README.md) · [平台指南](../README.zh-CN.md) · [共用设置与恢复](../../README.zh-CN.md)

最新：[2026-12-30 KlearData 生产真实验收](../../../docs/acceptance/social-oauth-live-2026-12-30.md)。

**离线测试通过，真实取数待验收。** 入库 ID、正文及计数均为合成内容。
详见[验证范围](../../../docs/acceptance/kuaishou-channels-offline-2026-12-29.md)。

`POST /v2/native/social/kuaishou/videos/detail` · `social.kuaishou.video.detail.v2` · [正式接口说明](https://docs.kleardata.ai/zh/capabilities/native-http%3Asocial.kuaishou.video.detail.v2)
契约核对日期：2026-12-29。

## 输入与预期结果

photo_id 使用精确数字作品 ID 的**字符串形式**，或精确 eID，不传主页 ID 或 URL。
本例显式使用详情 v2，不能假定 v1 的响应结构或身份字段与其兼容。

合成 v2 响应演示 data.data.photos[]。数字 ID/eID 应与返回身份（如 photo_id 或
originalPhotoId）对应；缺失或不明确时停止。样例的小整数是合成数据，实际 ID 可能超出
JavaScript 安全整数范围；保留原始响应，并取得精确字符串标识后再发起后续请求。

业务字段及统计是可选观察，不是逐字稿、已验证体验或销量。本配方保存元数据，不下载或播放媒体。

## 执行一次请求

完成[设置](../../README.zh-CN.md)后在仓库根目录执行。首次复制、替换全部占位符，
确认请求预算，并按共用指南为新逻辑请求生成 REQUEST_KEY。一次采购只选择一种客户端；
page1.json 已存在时先选新文件名，重定向会覆盖原文件。

```sh
RECIPE=examples/kuaishou/video_detail
cp -n "$RECIPE/request.example.json" "$RECIPE/request.json"
```

Python 3.12+：

```sh
uv run --frozen python -m examples.kuaishou.video_detail.python.main \
  --input "$RECIPE/request.json" --idempotency-key "$REQUEST_KEY" > "$RECIPE/page1.json"
```

Node.js 22+：

```sh
node "$RECIPE/nodejs/main.mjs" \
  --input "$RECIPE/request.json" --idempotency-key "$REQUEST_KEY" > "$RECIPE/page1.json"
```

也可选择 cURL 7.76+：

```sh
curl --silent --show-error --fail-with-body --max-time 130 \
  --request POST "$KLEARDATA_BASE_URL/v2/native/social/kuaishou/videos/detail" \
  --header "Authorization: Bearer $KLEARDATA_API_KEY" \
  --header "Idempotency-Key: $REQUEST_KEY" \
  --header 'Content-Type: application/json' --data-binary @"$RECIPE/request.json" \
  --dump-header "$RECIPE/page1-curl.headers" --output "$RECIPE/page1-curl.json" \
  --write-out '%{stderr}HTTP %{http_code}\n'
```

单次示例上限 **8 Credits**，不是单价或采购授权；先核对当前权限与价格，合法空页也可能收费。
客户端只发一次有界 POST，保留全部数据，不自动重试、轮询、翻页或切版本。
退出 0 只验证能力、请求身份和费用上限，不证明业务字段完整；1 为本地拒绝/API 失败，
2 为待完成或不可确认。继续执行前，按[原结果恢复](../../README.zh-CN.md#待完成与已保存结果)
保留原请求体与原键；缺字段不构成再次采购相同结果的理由。
