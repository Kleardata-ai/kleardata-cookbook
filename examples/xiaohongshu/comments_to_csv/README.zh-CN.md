# 将已保存评论导出为 CSV

[English](README.md) · [完整流程](../keyword_to_comments/README.zh-CN.md)

**本地配方，离线测试通过。** 仅需 Python 3.12+ 标准库，无需凭据、网络、额外页面或 Credits。
输入为已保存的成功 `social.xhs.note.comments` 完整响应，须有明确的 `data.data.comments` 数组。
从仓库根目录运行。

```sh
python3 -m examples.xiaohongshu.comments_to_csv.python.main \
  --input examples/xiaohongshu/note_comments/response.example.json \
  --output examples/xiaohongshu/comments_to_csv/comments-synthetic.csv
```

## Fields

| CSV column | Saved JSON field |
| --- | --- |
| request_id | meta.request_id |
| note_id | comment.note_id |
| comment_id | comment.id |
| content | comment.content |
| author_name | comment.user.nickname |
| author_id | comment.user.userid |
| like_count | comment.like_count |
| reply_count | comment.sub_comment_count |
| timestamp | comment.time |

## 输出与失败处理

合成文件导出一行。处理真实数据时替换 `--input` 为已确认的保存结果，使用新的输出文件名。
输出采用带 BOM 的 UTF-8；逗号、引号与多行正文通过标准 CSV 引号保留。
可选字段缺失或 null 写空单元格，明确的空评论数组导出只有表头的 CSV。

评论数组缺失/null、错误能力、错误响应、无效元数据或损坏记录都会在创建文件前拒绝。
已有 CSV 不覆盖；退出 0 在 stderr 报告行数，退出 1 明确报告失败，不回显评论正文。

可能被电子表格解释为公式的文本（以 `=`、`+`、`-`、`@` 开始，含前导空白情况），
以及以制表符/换行开始的文本，会添加单引号前缀。这是可见的 CSV 转义，原 JSON 不修改。
在表格软件中将标识列按文本导入以保留格式。CSV 是选定字段视图，不替代完整原件。

接着使用[评论洞察配方](../comments_to_insights/README.zh-CN.md)，对保存的 CSV 计数、
按 ID 去重，准备评论正文与标识，再生成带证据引用的单页分析。
