# 从关键词到一条快手作品详情

[English](README.md) · [平台指南](../README.zh-CN.md) · [设置](../../README.zh-CN.md)

最新：[2026-12-30 KlearData 生产真实验收](../../../docs/acceptance/social-oauth-live-2026-12-30.md)。

**合成离线流程，真实调用待验收。** 一页搜索中选定精确作品身份，再读取详情 v2。
最多两个新请求：搜索上限 24 Credits，详情 8，合计示例上限 **32 Credits**，不是报价或采购授权。
已有适用保存结果就复用。

1. 按[搜索 v1](../video_search/README.zh-CN.md)保存确认成功的响应，检查实际作品记录。
   合成结构为 data.data.mixFeeds[].feed.photo_id。明确空数组则结束，缺失数据或结果未确认时停止。
2. 保留精确数字字符串 ID 或 eID。Python JSON 整数无损；JavaScript 的不安全数字不能
   舍入后再 String 转换。优先取精确字符串/eID，或无损解析保存的原响应，不用用户 ID、URL 或猜测值替代。
3. 同一值放入[详情 v2](../video_detail/README.zh-CN.md)的 input.photo_id，单独生成键和预算。
   有 data.data.photos[] 时核对身份，不一致就停止。保留完整响应、各自原请求与原键以便恢复。

## 无 Key 试跑选择步骤

下列命令只用合成文件打印请求，不发 HTTP、不创建文件，小整数 ID 仅作结构演示。

Python：

```sh
python3 - <<'PY'
import json
from pathlib import Path

page = json.loads(Path("examples/kuaishou/video_search/response.example.json").read_text())
value = page["data"]["data"]["mixFeeds"][0]["feed"]["photo_id"]
if type(value) is int:
    value = str(value)
if not isinstance(value, str) or not value.strip():
    raise SystemExit("Exact photo ID unavailable; no detail request.")
print(json.dumps({"input": {"photo_id": value}, "max_credits": 8}, indent=2))
PY
```

Node.js：

```sh
node --input-type=module - <<'JS'
import { readFileSync } from 'node:fs';
const page = JSON.parse(readFileSync('examples/kuaishou/video_search/response.example.json', 'utf8'));
const value = page.data.data.mixFeeds[0].feed.photo_id;
if (!(typeof value === 'string' && value.trim()) && !Number.isSafeInteger(value)) {
  throw new Error('Exact photo ID unavailable; no detail request.');
}
console.log(JSON.stringify({ input: { photo_id: String(value) }, max_credits: 8 }, null, 2));
JS
```

两者均打印字符串 photo_id: "9000001" 与 8 Credits 上限。
Node.js 命令遇到超出安全整数范围的数字 ID 会故意停止。API 客户端保留完整响应文本及大整数原字面量，
后续使用数据的代码仍需精确保留身份。

本流程不追加搜索页或评论，元数据和计数不能代替逐字稿、购买行为或真实性验证。
202/未知时先[恢复原任务](../../README.zh-CN.md#待完成与已保存结果)再考虑新采购。
详见[验证范围](../../../docs/acceptance/kuaishou-channels-offline-2026-12-29.md)。
