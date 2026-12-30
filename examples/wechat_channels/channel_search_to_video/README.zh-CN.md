# 在指定视频号内搜索，再核对有效作品引用

[English](README.md) · [平台指南](../README.zh-CN.md) · [设置](../../README.zh-CN.md)

最新：[2026-12-30 KlearData 生产真实验收](../../../docs/acceptance/social-oauth-live-2026-12-30.md)。

**仅离线控制项通过，真实取数待验收。** 从已知 finder username 和关键词开始，
不是微信全站搜索。读取[号内一页搜索](../video_search/README.zh-CN.md)，保留完整结果、
选中记录及对应关系，raw 模式可能改变布局。

## 搜索文档 ID 不是作品引用

正式最小搜索样例在条目中只有 doc_id 和标题，本仓库使用合成内容复现该结构。
**这种结果必须在详情前停止。** 不改名 doc_id 为 object_id，不从标题推测身份，
也不额外采购其他查询掩盖引用缺失。

实际选中结果有数字字符串 objectId 或当前有效 exportId 时，
[详情配方](../video_detail/README.zh-CN.md)使用对应 object_id/export_id。
用户已提供且明确属于同一选中作品的合法分享链接也是正式支持的引用。
精确保留身份，确认引用属于目标作品；export 会过期。这些条件字段不保证每个搜索条目都会返回。

确认引用可用后，才用新键、单独预算请求详情；已提供匹配 nonce 时一并保留。
核对解析后实际身份，引用不可用或身份不一致时停止。raw=false 与 raw=true 布局可能不同。

## 无 Key 试跑缺引用停止逻辑

下列命令只检查合成精简搜索结构并打印结果，不发 HTTP 或创建文件。
它们是选择控制项，不是适配所有 raw 响应或任意布局的通用解析器。

Python：

```sh
python3 - <<'PY'
import json
import re
from pathlib import Path

page = json.loads(Path("examples/wechat_channels/video_search/response.example.json").read_text())
item = page["data"]["data"]["items"][0]
object_id, export_id = item.get("objectId"), item.get("exportId")
if isinstance(object_id, str) and re.fullmatch(r"[0-9]{1,32}", object_id):
    result = {"input": {"object_id": object_id}, "max_credits": 17}
elif isinstance(export_id, str) and export_id.startswith("export/") and len(export_id) > 7:
    result = {"input": {"export_id": export_id}, "max_credits": 17}
else:
    result = {"detail_ready": False, "reason": "No documented detail reference; doc_id is insufficient."}
print(json.dumps(result, indent=2))
PY
```

Node.js：

```sh
node --input-type=module - <<'JS'
import { readFileSync } from 'node:fs';
const page = JSON.parse(readFileSync('examples/wechat_channels/video_search/response.example.json', 'utf8'));
const item = page.data.data.items[0];
let result;
if (typeof item.objectId === 'string' && /^[0-9]{1,32}$/.test(item.objectId)) {
  result = { input: { object_id: item.objectId }, max_credits: 17 };
} else if (typeof item.exportId === 'string' && item.exportId.startsWith('export/') && item.exportId.length > 7) {
  result = { input: { export_id: item.exportId }, max_credits: 17 };
} else {
  result = { detail_ready: false, reason: 'No documented detail reference; doc_id is insufficient.' };
}
console.log(JSON.stringify(result, null, 2));
JS
```

两者均输出 detail_ready=false：合成记录只有 doc_id，没有可用详情引用。
不能用该合成 ID 购买详情；已有正式支持的作品引用时可以独立运行详情配方。

搜索与有条件的有效详情各以 17 Credits 为示例上限，合计**最多 34 Credits**，不是报价或采购授权。
无引用时止于一次搜索。各步保留原体/原键，不确定时先[恢复原结果](../../README.zh-CN.md#待完成与已保存结果)。
本流程不追加页面、账号查询、媒体下载或转写。
详见[验证范围](../../../docs/acceptance/kuaishou-channels-offline-2026-12-29.md)。
