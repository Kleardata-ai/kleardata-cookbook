# 5 分钟本地试跑，无需 API Key

[English](offline.md) · [Cookbook](../README.zh-CN.md) · [常见问题](../docs/troubleshooting.zh-CN.md)

用仓库自带的合成数据生成作品 CSV 和可引用的分析材料。需要 Python 3.12+ 和
macOS/Linux 终端。演示仅用标准库，无需账户、API Key、OAuth 登录、pip install 或 uv sync。

## 下载完整仓库

下载并解压仓库，或使用下面的克隆命令。克隆会下载源代码，不调用数据 API；已有仓库则跳过：

```sh
git clone https://github.com/Kleardata-ai/kleardata-cookbook.git
cd kleardata-cookbook
python3 --version
```

在仓库根目录运行，Python 才能找到 examples/。python3 不存在或版本低于 3.12 时，
先安装支持的 Python。

## 执行本地演示

```sh
DEMO_DIR="$(mktemp -d)"
python3 -m examples.douyin.keyword_to_video.python.main \
  --search examples/douyin/keyword_to_video/search.example.json \
  --detail examples/douyin/keyword_to_video/detail.example.json \
  --keyword '扫地机器人' --output "$DEMO_DIR/results"
printf '%s\n' "$DEMO_DIR/results"
```

程序会打印覆盖摘要，最后一行是输出目录。mktemp 每次选择新的父目录，重复执行不会覆盖
之前的导出。记住该路径，需要保留的文件请在系统清理临时目录前另存。

| 文件 | 预期结果 |
| --- | --- |
| videos.csv | UTF-8 BOM，表头加 4 行数据；搜索与详情保持独立快照 |
| analysis-input.json | 原始合成描述、可缺失指标、来源编号与覆盖统计 |

| 覆盖字段 | 预期值 |
| --- | --- |
| search_records | 4 |
| excluded_related_search_cards | 1 |
| unique_videos | 3 |
| selected_details | 1 |
| snapshot_rows | 4 |
| search_with_description / search_without_description | 2 / 1 |

相关搜索卡片单独统计；选中详情不是第四个独立作品。缺失指标在 CSV 中为空、JSON 中为 null，
返回的 0 仍保留为 0。合成 JSON 中的 Credits 是样例元数据，不是执行此本地命令的费用。
原始合成文件保持不变。

失败时保留错误并查看[环境与恢复索引](../docs/troubleshooting.zh-CN.md)，
不要用猜测的真实数据替换输入来让试跑通过。

## 从文件继续

[完整抖音流程](../examples/douyin/keyword_to_video/README.zh-CN.md)说明字段、预算及真实数据的选择步骤。
可将生成的 JSON 配合[中文提示词](../examples/douyin/keyword_to_video/prompt.zh-CN.md)或
[英文提示词](../examples/douyin/keyword_to_video/prompt.md)使用。
[参考报告](../examples/douyin/keyword_to_video/report.example.zh-CN.md)是作者编写的合成示例，
本命令不会调用 AI 模型。

准备好真实取数后，先选择 [API Key 或 OAuth](oauth.zh-CN.md)，再按
[REST 快速开始](rest.zh-CN.md)明确请求预算。本地试跑不授予账户权限，也不代表已授权付费调用。
