# 读取一条视频号作品详情

[English](README.md) · [平台指南](../README.zh-CN.md) · [共用设置与恢复](../../README.zh-CN.md)

最新：[2026-12-30 KlearData 生产真实验收](../../../docs/acceptance/social-oauth-live-2026-12-30.md)。

**离线测试通过，真实取数待验收。** 入库 ID、正文及计数均为合成内容。
详见[验证范围](../../../docs/acceptance/kuaishou-channels-offline-2026-12-29.md)。

`POST /v1/native/social/wechat-channels/videos/detail` · `social.wechat_channels.video.detail` · [正式接口说明](https://docs.kleardata.ai/zh/capabilities/native-http%3Asocial.wechat_channels.video.detail)
契约核对日期：2026-12-29。

## 输入与预期结果

至少提供一种正式引用：最多 32 位数字字符串 object_id、以 export/ 开头且不超过
2048 字符的 export_id，或不超过 256 字符的有效 weixin.qq.com/sph/... 分享链接。
可选数字字符串 object_nonce_id 随 object_id 使用，不能单独定位视频。
客户端在请求前校验这些格式并保留已提供字段；API 优先 object_id，其次 export_id，最后
share_url。尽量只提供目标引用以免歧义；export 引用会过期，应使用当前有效值。

模板采用 object_id、raw: false。改用其他引用时，删除 object_id 占位字段后填写对应字段，
不要把旧占位符留在旁边。raw 必须是 JSON 布尔值，raw 响应的业务布局可能不同。

合成精简响应演示 data.data.id、title。返回对象 ID 时核对对应关系；export/分享链接解析后
仍需确认实际作品身份，传输成功不等于已命中目标。无引用或身份不一致则停止。
搜索 doc_id 不能改名为 object_id；保留完整 URL 参数与 JSON。
本例只保存元数据，不下载、播放或转写视频。

## 执行一次请求

完成[设置](../../README.zh-CN.md)后在仓库根目录执行。首次复制、替换全部占位符，
确认请求预算，并按共用指南为新逻辑请求生成 REQUEST_KEY。一次采购只选择一种客户端；
page1.json 已存在时先选新文件名，重定向会覆盖原文件。

```sh
RECIPE=examples/wechat_channels/video_detail
cp -n "$RECIPE/request.example.json" "$RECIPE/request.json"
```

Python 3.12+：

```sh
uv run --frozen python -m examples.wechat_channels.video_detail.python.main \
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
  --request POST "$KLEARDATA_BASE_URL/v1/native/social/wechat-channels/videos/detail" \
  --header "Authorization: Bearer $KLEARDATA_API_KEY" \
  --header "Idempotency-Key: $REQUEST_KEY" \
  --header 'Content-Type: application/json' --data-binary @"$RECIPE/request.json" \
  --dump-header "$RECIPE/page1-curl.headers" --output "$RECIPE/page1-curl.json" \
  --write-out '%{stderr}HTTP %{http_code}\n'
```

单次示例上限 **17 Credits**，不是单价或采购授权；先核对当前权限与价格，合法空页也可能收费。
客户端只发一次有界 POST，保留全部数据，不自动重试、轮询、翻页或切版本。
退出 0 只验证能力、请求身份和费用上限，不证明业务字段完整；1 为本地拒绝/API 失败，
2 为待完成或不可确认。继续执行前，按[原结果恢复](../../README.zh-CN.md#待完成与已保存结果)
保留原请求体与原键；缺字段不构成再次采购相同结果的理由。
