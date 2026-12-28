# KlearData Cookbook

[English](README.md) · [接口文档](https://docs.kleardata.ai/) · [控制台](https://dashboard.kleardata.ai/)

KlearData API 的 Python 与 cURL 调用示例。从一次有明确预算的请求开始，
保存完整 JSON 响应，再按实际需要获取下一页。

## 示例

| 示例 | 能力标识 | 验证状态 |
| --- | --- | --- |
| [小红书笔记评论](examples/xiaohongshu/note_comments/README.zh-CN.md) | `social.xhs.note.comments` | 离线测试通过，真实调用待验收 |

首个示例目前为候选。响应文件使用合成数据；真实成功调用、成功后的同键重放和
已保存结果读取仍待验收，不能把离线测试视为线上可用性证明。

## 开始使用

1. 打开示例，先看验证状态。
2. 在 [KlearData 控制台](https://dashboard.kleardata.ai/)创建自己的 API Key。
3. 在本地配置凭据、替换示例输入，并确认本次预算。
4. 选择 Python 或 cURL 执行。每一页都是独立请求。

示例不会自动重试、翻页或切换服务。超时不等于原请求没有执行；保留原幂等键，
按返回的恢复指引处理，确认原任务后再决定是否发起新的付费执行。

凭据和实际返回文件只保存在本地，入库响应只含合成数据。正式规则见
[鉴权](https://docs.kleardata.ai/api/authentication)、
[调用与费用](https://docs.kleardata.ai/api/calling)和
[错误恢复](https://docs.kleardata.ai/api/errors)。

## 本地开发

需要 Python 3.12+ 和 [uv](https://docs.astral.sh/uv/)：

```sh
uv sync --frozen --group dev
uv run --frozen python -m pytest -q
uv run --frozen ruff check .
```

测试使用模拟 HTTP 传输，不执行付费 API 调用。接口契约由正式文档维护，
本仓库提供客户端示例。

## 许可证

[MIT](LICENSE)。
