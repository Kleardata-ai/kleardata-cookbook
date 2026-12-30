# 视频号内容 API 示例

[English](README.md) · [Cookbook](../../README.zh-CN.md) · [共用设置与恢复](../README.zh-CN.md)

最新：[2026-12-30 KlearData 生产真实验收](../../docs/acceptance/social-oauth-live-2026-12-30.md)。

| 任务 | 接口 | 范围 |
| --- | --- | --- |
| [内容搜索](video_search/README.zh-CN.md) | v1 | 一页 |
| [作品详情](video_detail/README.zh-CN.md) | v1 | 一个明确引用的作品 |
| [串联与边界](channel_search_to_video/README.zh-CN.md) | 使用上述配方 | 显式确认身份再继续 |

每项提供 Python 3.12+、Node.js 22+、cURL 与合成文件；均为离线测试，真实取数待验收。
[验证范围](../../docs/acceptance/kuaishou-channels-offline-2026-12-29.md)。
视频号搜索必须提供 finder username，属于指定号内搜索；doc_id 不能直接用作详情引用。
