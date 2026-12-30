# 从关键词到一条抖音视频详情

[English](README.md) · [Cookbook](../../../README.zh-CN.md) · [设置](../README.zh-CN.md)

最新：[2026-12-30 KlearData 生产真实验收](../../../docs/acceptance/social-oauth-live-2026-12-30.md)。

找到相关视频，再保留完整详情响应。本任务串联两个真实 API 配方入口，不批量采集，
也不分析媒体本身。**合成 HTTP 离线流程通过，真实调用待验收。**

## 范围与预算

| 步骤 | 配方 | API | 示例上限 |
| --- | --- | --- | --- |
| 一页搜索 | [video_search](../video_search/README.zh-CN.md) | POST /v1/native/social/douyin/videos/search | 17 Credits |
| 选中一条详情 | [video_detail](../video_detail/README.zh-CN.md) | POST /v1/native/social/douyin/videos/detail | 8 Credits |

最多两个新逻辑请求，合计示例上限 **25 Credits**，不是单价或采购授权。
搜索与详情分别使用不同键，同次重放保留原键；改变输入、页面或能力时单独确认预算和新键。
读取保存结果不购买新页。

## 1. 搜索并选中视频

按[搜索配方](../video_search/README.zh-CN.md)设置 input.keyword 与本例 content_type: "1"，
把已确认成功结果保存为 examples/douyin/video_search/page1.json，检查实际返回视频记录。
合成示例使用 data.data.aweme_list[].aweme_id；正式文档还列有
items[].aweme_info.aweme_id、itemList[].AwemeInfo.AwemeId 等结构。
不要扁平化或静默丢弃完整响应。

选中**一条**相关且具有非空字符串视频 ID 的记录，保留它与原搜索结果的对应关系。
明确空数组时结束；列表缺失/null 或 ID 无效则是选择未确认，不等于零匹配。
搜索待完成、失败或未知时同样停止。不能用作者 ID、缩略图、URL、摘要或猜测值替代视频 ID。

## 2. 读取同一视频详情

将同一值填入[详情配方](../video_detail/README.zh-CN.md)的 input.video_id，确认预算并生成新键，
完整保存至 examples/douyin/video_detail/page1.json。实际返回该结构时核对
data.data.aweme_detail.aweme_id；身份缺失或不同就停止解读，不能仅凭相似描述确认匹配。

保留全部字段和 URL 参数，desc 的标记只按不可信文本显示。统计和描述不是逐字稿、
已核实事实、销量或购买行为。本流程不请求评论、作者、额外搜索页、媒体下载、
语音转写或持续监控。

## 无凭据试跑选择步骤

以下只读取合成文件，打印一份详情请求，不发 HTTP 或创建结果：

```sh
python3 - <<'PY'
import json
from pathlib import Path

page = json.loads(Path("examples/douyin/video_search/response.example.json").read_text())
video_id = page["data"]["data"]["aweme_list"][0]["aweme_id"]
print(json.dumps({"input": {"video_id": video_id}, "max_credits": 8}, indent=2))
PY
```

它打印 video_id: synthetic-video-1 及 8 Credits 上限。合成 ID 只是结构演示，
不能据此在生产购买结果。

## 验证与恢复

[离线验证范围](../../../docs/acceptance/douyin-offline-2026-12-29.md)记录路由、身份、
响应保留及拒绝/未知结果检查。两步 Python 测试调用实际入口，核对同一视频 ID、不同键及合计预算；
Node.js 测试独立验证两个客户端。

```sh
uv run --frozen python -m pytest -q tests/test_douyin_recipes.py
node --test tests/douyin_recipes.test.mjs
```

真实验收仍以当前账户权限与价格为准，记录服务/环境和日期，不提交私密数据。
202 或不确定时按[原结果恢复](../README.zh-CN.md#待完成与已保存结果)操作。
此处离线观察不能证明生产可用性。
