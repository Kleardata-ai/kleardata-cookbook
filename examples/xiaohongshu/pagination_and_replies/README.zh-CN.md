# 有界分页

[English](README.md) · [Cookbook](../../../README.zh-CN.md) · [共用设置](../README.zh-CN.md)

回复更新：[2026-12-30 生产重验](../../../docs/acceptance/social-oauth-live-2026-12-30.md)仍未通过，未扣费；第二页未发起。

**2026-12-29 评论 v1 已实际验收到第三页。** 详见
[第三页回执](../../../docs/acceptance/xiaohongshu-comments-page3-2026-12-29.md)。
搜索 v2 第二页的结果见[历史回执](../../../docs/acceptance/xiaohongshu-pagination-replies-2026-12-28.md)。
搜索用 v2、评论用 v1，详情 v2 不分页。客户端每次只发一次有界 POST，以下步骤均需显式执行。

## 选择下一页

| 操作 | 客户端目录 | 必须保留的上下文 |
| --- | --- | --- |
| 搜索 v2 | `note_search/` | 原查询及返回的完整页码、筛选输入 |
| 评论 v1 | `note_comments/` | 同一笔记 ID 及返回的完整 cursor、筛选输入 |

只使用已确认成功的响应。`meta.next_input` 为 null 时停止；否则复制**全部字段**，
保持类型和值不变。原始 has_more 或业务 cursor 本身不构成经校验的续页输入。
不跨版本或笔记混用输入；重复的输入也不能证明翻页成功，应停止而非循环。

以下默认将保存的评论第二页继续为第三页。其他操作请选择对应的保存页和新请求文件名：

```sh
PREVIOUS_PAGE=examples/xiaohongshu/note_comments/page2.json
NEXT_REQUEST=examples/xiaohongshu/note_comments/page3-request.json
```

按运行时选择一种复制命令，不发 HTTP；无效/null 输入或输出已存在时拒绝写入，完整保留返回对象。

Python：

```sh
python3 - "$PREVIOUS_PAGE" "$NEXT_REQUEST" <<'PY'
import json
import sys
from pathlib import Path
payload = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
following = payload.get("meta", {}).get("next_input")
if not isinstance(following, dict) or not following:
    raise SystemExit("No validated next page; no request file created.")
with Path(sys.argv[2]).open("x", encoding="utf-8") as output:
    json.dump({"input": following, "max_credits": 8}, output, ensure_ascii=False, indent=2)
PY
```

Node.js：

```sh
node --input-type=module - "$PREVIOUS_PAGE" "$NEXT_REQUEST" <<'JS'
import { readFile, writeFile } from 'node:fs/promises';
const payload = JSON.parse(await readFile(process.argv[2], 'utf8'));
const following = payload.meta?.next_input;
if (!following || typeof following !== 'object' || Array.isArray(following) || !Object.keys(following).length) {
  console.error('No validated next page; no request file created.');
  process.exit(2);
}
await writeFile(process.argv[3], JSON.stringify({ input: following, max_credits: 8 }, null, 2), { encoding: 'utf8', flag: 'wx' });
JS
```

## 执行一次新页面请求

核对完整上下文和显式预算，按[共用设置](../README.zh-CN.md)生成新的 NEXT_REQUEST_KEY，
然后选择一种匹配的客户端。恢复该页时保留原键和请求体；page3.json 已存在时选择新输出文件名。

```sh
uv run --frozen python -m examples.xiaohongshu.note_comments.python.main \
  --input "$NEXT_REQUEST" --idempotency-key "$NEXT_REQUEST_KEY" \
  > examples/xiaohongshu/note_comments/page3.json
```

```sh
node examples/xiaohongshu/note_comments/nodejs/main.mjs \
  --input "$NEXT_REQUEST" --idempotency-key "$NEXT_REQUEST_KEY" \
  > examples/xiaohongshu/note_comments/page3.json
```

从头验收三页评论时，最多三个逻辑请求，每次上限 8 Credits，合计示例上限 **24 Credits**；
这不是单价或采购授权。已有保存页时，只购买本次要求的续页，读取结果不重新抓取前面的页面。
不要为两种语言重复购买同一页；合法空页也可能收费。

待完成、失败或结果未知时停止，按[原任务恢复](../README.zh-CN.md)处理，不用新键绕过失败。
旧 cursor 被 422 拒绝时，正式接口说明提供了重读保存结果以刷新受支持续页输入的方法，
无需再次采购原页面。

## 保存并核对结果

确认页面能力与原始身份，比较评论 ID 的新增和重叠并保留完整 JSON。
确认成功后，可在本地导出该页一级评论：

```sh
python3 -m examples.xiaohongshu.comments_to_csv.python.main \
  --input examples/xiaohongshu/note_comments/page3.json \
  --output examples/xiaohongshu/comments_to_csv/comments-page3.csv
```

本次第三页返回 15 个新 ID，与前两页保留的 30 个 ID 无重叠，CSV 为 15 行；
保存结果与跨语言同键重放一致。未继续第四页。不同执行之间的页大小和排序可能变化，
本次不代表完整采集。

回复属于独立能力，不在本指南已验证的评论/搜索流程内；这里不宣称回复取数或回复续页成功。
