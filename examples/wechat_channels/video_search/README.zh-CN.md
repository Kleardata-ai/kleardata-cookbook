# 在指定视频号内搜索内容

[English](README.md) · [平台指南](../README.zh-CN.md) · [共用设置与恢复](../../README.zh-CN.md)

最新：[2026-12-30 KlearData 生产真实验收](../../../docs/acceptance/social-oauth-live-2026-12-30.md)。

**离线测试通过，真实取数待验收。** 入库 ID、正文及计数均为合成内容。
详见[验证范围](../../../docs/acceptance/kuaishou-channels-offline-2026-12-29.md)。

`POST /v1/native/social/wechat-channels/videos/search` · `social.wechat_channels.video.search` · [正式接口说明](https://docs.kleardata.ai/zh/capabilities/native-http%3Asocial.wechat_channels.video.search)
契约核对日期：2026-12-29。

## 输入与预期结果

这是**指定视频号内搜索**，不是微信全站搜索。必须同时提供 username 和 keyword：
username 是精确 v2_<十六进制>@finder 标识（最多 256 字符），keyword 最多 100 个
Unicode 字符且非空。昵称、主页 URL 不能代替 finder username。
使用已知频道标识，本配方不查询账号资料。

合成文件使用 raw: false，演示 data.data.items[]、doc_id、title、username 和 keyword。
raw: true 是 JSON 布尔值，布局可能变化；完整保留响应，不扁平化。
**doc_id 不是 object_id 或 export_id。** 正式最小示例只有 doc_id，不能仅凭它构造详情请求。

另行确认预算后，续页应复制非空 meta.next_input 的整个对象，保留 username、keyword、
raw 模式和不透明 cursor。null 表示未提供经校验续页输入，不证明已取得频道全部历史。
代码不自动读取其他页面。

## 执行一次请求

完成[设置](../../README.zh-CN.md)后在仓库根目录执行。首次复制、替换全部占位符，
确认请求预算，并按共用指南为新逻辑请求生成 REQUEST_KEY。一次采购只选择一种客户端；
page1.json 已存在时先选新文件名，重定向会覆盖原文件。

```sh
RECIPE=examples/wechat_channels/video_search
cp -n "$RECIPE/request.example.json" "$RECIPE/request.json"
```

Python 3.12+：

```sh
uv run --frozen python -m examples.wechat_channels.video_search.python.main \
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
  --request POST "$KLEARDATA_BASE_URL/v1/native/social/wechat-channels/videos/search" \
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
