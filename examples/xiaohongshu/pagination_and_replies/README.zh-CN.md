# 有界分页与评论回复

[English](README.md) · [Cookbook](../../../README.zh-CN.md) · [共用设置](../README.zh-CN.md)

**部分真实验收：搜索第二页通过，评论续页与回复仍阻塞。**
详见[回执](../../../docs/acceptance/xiaohongshu-pagination-replies-2026-12-28.md)。 本指南扩展已验收的单页流程：搜索 v2、评论 v1、回复 v1，详情 v2 无需分页。
每个脚本只请求一页，以下每一步都由用户显式执行。

## 选择下一页

| 操作 | 客户端目录 | 需保留的上下文 |
| --- | --- | --- |
| 搜索 v2 | `note_search/` | 原关键词及完整页码/筛选字段 |
| 评论 v1 | `note_comments/` | 相同笔记 ID 与完整 cursor 输入 |
| 回复 v1 | `comment_replies/` | 相同笔记 ID、父评论 ID 与完整 start 输入 |

只读取已确认的成功响应。`meta.next_input` 为 null 时停止；为对象时复制**全部字段**。
原始 `has_more` 或业务 token 本身不代表存在获准的下一页，不跨版本或父评论混用游标。
重复相同的下一页输入不能证明进度，应停止而不是循环请求。

从仓库根目录选择上一页及新的请求文件名：

```sh
PREVIOUS_PAGE=examples/xiaohongshu/note_search/page1.json
NEXT_REQUEST=examples/xiaohongshu/note_search/next-request.json
```

按运行时选择一种复制方式；两者都会拒绝 null/无效续页输入与已存在的输出文件。
只创建请求文件，不调用 API。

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

Node.js:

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

## 显式提交一个新页面

检查复制后的上下文和预算上限，生成**新键**，使用匹配的配方及 `--input "$NEXT_REQUEST"` 请求，
将结果另存为 `page2.json` 等新文件。不要把两种语言客户端当作两次新请求都运行；
恢复或重放该页时保留该页原键。

开始前确定有限页数和总预算。本次验收扩展范围是搜索第 2 页、评论第 2 页、一个回复串，
服务提供续页时再读第 2 页回复：最多 4 个新请求，每次上限 8 Credits，总上限 32 Credits。
这是验收预算上限，不承诺单价。合法空页也可能收费；等待、失败或结果未知时停止，
按[原结果恢复说明](../README.zh-CN.md)处理。

## 独立读取回复

评论页确认后，选择一条有回复的父评论，按 [v1 回复配方](../comment_replies/README.zh-CN.md)操作。
每页保留笔记和父评论两个 ID。没有下一页输入时停止，不拼造 start 强行翻页。

每页评论分别保存，[CSV 导出器](../comments_to_csv/README.zh-CN.md)可为各页一级评论单独导出文件，
会拒绝回复响应。保留原 JSON，检查重叠时比较 ID，不静默删记录。
实时排序和评论变化可能影响页边界，有限页样本不代表平台完整、不可变快照。
