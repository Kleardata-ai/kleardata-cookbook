# 从关键词到一篇笔记的评论与 CSV

[English](README.md) · [Cookbook](../../../README.zh-CN.md)

找到笔记、读取上下文，再把一页评论导出为 CSV。此流程串联三个可运行 API 配方与一次本地转换，
由用户分步确认，范围与预算明确。

**验证状态：2026-12-28 KlearData 生产真实验收通过。** 三个指定版本的接口、跨语言同键重放、
保存结果读取以及真实 15 行 CSV 均已验证，详见[回执](../../../docs/acceptance/xiaohongshu-2026-12-28.md)。
入库样例不含真实笔记、作者或评论。

## 版本

| 步骤 | HTTP 路径 | 预期 meta.api_name |
| --- | --- | --- |
| 搜索 v2 | `/v2/native/social/xhs/notes/search` | `social.xhs.note.search.v2` |
| 详情 v2 | `/v2/native/social/xhs/notes/detail` | `social.xhs.note.detail.v2` |
| 评论 v1 | `/v1/native/social/xhs/notes/comments` | `social.xhs.note.comments` |

v1 与 v2 是独立契约，跨步骤传递选中的笔记 ID，不混用游标或幂等键。
v1 的失败不能证明 v2 不可用。

## 范围与预算

- 一个关键词、一页搜索。
- 手动选择**一篇**有有效 ID 的笔记。
- 同一 ID 各请求一次详情与一页一级评论。
- 最多三个新逻辑请求，每次上限 8 Credits，示例**总预算上限 24 Credits**，不承诺单价。
- CSV 转换完全本地，不请求 API；不获取回复、不自动翻页、重试或遍历更多笔记。

真实请求前核对当前价格与账户权限，指南本身不授予付费授权。
任一步等待、失败或无法确认时停止，先恢复原请求，不换键绕过范围或预算。

## 1. 搜索一页

先完成[共用设置](../README.zh-CN.md)，再从仓库根目录按[笔记搜索](../note_search/README.zh-CN.md)
选择 Python、Node.js 或 cURL。修改关键词，保留请求文件、原键与完整结果，
结果保存为 `examples/xiaohongshu/note_search/page1.json`。
v2 搜索样例不传可选筛选，取值以 v2 正式契约为准。

只有 HTTP 200 且响应确认后，查看 `data.data.items[]`，选择一项 `model_type=note`、
`note.id` 非空的笔记。合法空结果时结束流程，不把广告、非笔记项或缺失标识当作有效笔记。

## 2. 读取所选笔记详情

打开[笔记详情](../note_detail/README.zh-CN.md)，将选中 ID 填入 `input.note_id`，
确认该请求预算、生成独立新键并选择一种客户端运行。
保存到 `examples/xiaohongshu/note_detail/page1.json`，核对返回 ID。
已核对样例使用 `data.data[].note_list[]`，保留完整正文与字段。

## 3. 读取一页评论

按[笔记评论](../note_comments/README.zh-CN.md)使用**同一笔记 ID**，单独确认预算并使用另一个新键。
确认后保存到 `examples/xiaohongshu/note_comments/page1.json`。
明确的空评论数组可以是成功页，数据缺失或不可用是另一种结果。
此三请求流程不请求评论回复，也不继续 `meta.next_input`。

每一步分别保留自己的原键；只在恢复该步原请求时复用，搜索键不能用作详情或评论键。
保存结果的 GET 读取不推进页面，也不重新购买结果。

## 4. 本地转换已保存评论

从仓库根目录运行，并使用新的输出文件名：

```sh
uv run --frozen python -m examples.xiaohongshu.comments_to_csv.python.main \
  --input examples/xiaohongshu/note_comments/page1.json \
  --output examples/xiaohongshu/comments_to_csv/comments.csv
```

字段映射与电子表格处理见[评论转 CSV](../comments_to_csv/README.zh-CN.md)。
原 JSON 不变，CSV 只含选定字段，不代表完整业务原文归档或整篇笔记的全部评论。

接着可用[评论洞察配方](../comments_to_insights/README.zh-CN.md)，复用已保存文件，
准备分析输入并生成带证据引用、注明单页覆盖的用户需求与内容选题报告。

## 无需 Key 试跑最后一步

以下命令只读取仓库中的合成评论文件，不发 HTTP：

```sh
python3 -m examples.xiaohongshu.comments_to_csv.python.main \
  --input examples/xiaohongshu/note_comments/response.example.json \
  --output examples/xiaohongshu/comments_to_csv/comments-synthetic.csv
```

会导出一行合成记录；输出文件已存在时拒绝覆盖。
真实验收另记服务环境、日期、调用方版本、安全请求 ID 与实际结果，真实载荷和凭据不入库。
