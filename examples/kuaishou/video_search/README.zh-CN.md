# 搜索一页快手作品

[English](README.md) · [平台指南](../README.zh-CN.md) · [共用设置与恢复](../../README.zh-CN.md)

最新：[2026-12-30 KlearData 生产真实验收](../../../docs/acceptance/social-oauth-live-2026-12-30.md)。

**离线测试通过，真实取数待验收。** 入库 ID、正文及计数均为合成内容。
详见[验证范围](../../../docs/acceptance/kuaishou-channels-offline-2026-12-29.md)。

`POST /v1/native/social/kuaishou/videos/search` · `social.kuaishou.video.search` · [正式接口说明](https://docs.kleardata.ai/zh/capabilities/native-http%3Asocial.kuaishou.video.search)
契约核对日期：2026-12-29。

## 输入与预期结果

使用不超过 100 个 Unicode 字符的非空 keyword 读取一页作品。
可选筛选值为快手专用字符串：sort_type 为 all/newest/most_likes，publish_time 为
all/one_day/one_week/one_month，duration 为 all/under_1_min/1_to_5_min/over_5_min。
首页示例省略筛选与 cursor，不照搬抖音的数字字符串。

合成文件演示 data.data.mixFeeds[].feed 中的 photo_id、caption；实际记录结构可能不同，
选中相关作品前核对真实身份。明确空数组是正常空页，缺失/null 不能当成零作品。
另行续页只复制非空 meta.next_input 的整个对象并确认预算，不自行使用 pcursor 拼造请求。

**作品 ID 必须精确保留。** 数字 ID 可能超过 JavaScript 安全整数范围。客户端输出原始响应文本，
后续不能用 JSON.parse 后的已舍入数字再 String 转换。优先使用响应给出的精确字符串/eID，
或无损解析保存的 JSON；无法精确恢复时停止。

## 执行一次请求

完成[设置](../../README.zh-CN.md)后在仓库根目录执行。首次复制、替换全部占位符，
确认请求预算，并按共用指南为新逻辑请求生成 REQUEST_KEY。一次采购只选择一种客户端；
page1.json 已存在时先选新文件名，重定向会覆盖原文件。

```sh
RECIPE=examples/kuaishou/video_search
cp -n "$RECIPE/request.example.json" "$RECIPE/request.json"
```

Python 3.12+：

```sh
uv run --frozen python -m examples.kuaishou.video_search.python.main \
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
  --request POST "$KLEARDATA_BASE_URL/v1/native/social/kuaishou/videos/search" \
  --header "Authorization: Bearer $KLEARDATA_API_KEY" \
  --header "Idempotency-Key: $REQUEST_KEY" \
  --header 'Content-Type: application/json' --data-binary @"$RECIPE/request.json" \
  --dump-header "$RECIPE/page1-curl.headers" --output "$RECIPE/page1-curl.json" \
  --write-out '%{stderr}HTTP %{http_code}\n'
```

单次示例上限 **24 Credits**，不是单价或采购授权；先核对当前权限与价格，合法空页也可能收费。
客户端只发一次有界 POST，保留全部数据，不自动重试、轮询、翻页或切版本。
退出 0 只验证能力、请求身份和费用上限，不证明业务字段完整；1 为本地拒绝/API 失败，
2 为待完成或不可确认。继续执行前，按[原结果恢复](../../README.zh-CN.md#待完成与已保存结果)
保留原请求体与原键；缺字段不构成再次采购相同结果的理由。
