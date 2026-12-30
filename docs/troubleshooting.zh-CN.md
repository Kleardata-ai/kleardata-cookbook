# 常见问题与恢复索引

[English](troubleshooting.md) · [Cookbook](../README.zh-CN.md) · [无 Key 试跑](../quickstarts/offline.zh-CN.md)

保留原输入、幂等键和已返回的任务引用。继续操作前先读 error.code、hint、next_action
及等待指引。下表链接到已有说明，API 契约继续由[正式错误指南](https://docs.kleardata.ai/zh/api/errors)维护。

| 现象 | 先做什么 | 继续阅读 |
| --- | --- | --- |
| 本地导入或配置错误 | 在仓库根目录运行，按配方使用 Python 3.12+ 或 Node.js 22+；API 配方只配置一种凭证。 | [离线环境准备](../quickstarts/offline.zh-CN.md)、[共用设置](../examples/README.zh-CN.md) |
| HTTP 401 / 403 | 检查凭证属于 KlearData 生产且账户具有权限；OAuth 到期按快速开始刷新，不反复登录或换账户恢复原任务。 | [API Key / OAuth 选择与恢复](../quickstarts/oauth.zh-CN.md) |
| Credits 不足或 max_credits_too_low | 核对实际报价、显式预算及适用额度；提高预算前先确认授权，上限不是固定单价。 | [Key 额度与账户余额的区别](../quickstarts/oauth.zh-CN.md)、[调用规则](https://docs.kleardata.ai/zh/api/calling) |
| HTTP 202 | 原任务尚在处理，保留 job_id/status_url，按返回的等待指引读取该任务。 | [待完成与已保存结果](../examples/README.zh-CN.md#待完成与已保存结果) |
| 超时或结果未知 | 停止后续流程；连接中断不代表未执行或未扣费。有原结果引用时先读取，否则按原请求体和原键执行正式恢复流程。 | [共用恢复说明](../examples/README.zh-CN.md#待完成与已保存结果)、[正式错误指南](https://docs.kleardata.ai/zh/api/errors) |
| HTTP 429 | 有 Retry-After 时遵守等待时间，并核对返回的恢复动作；不通过换键或换凭证绕过限流。 | [限流与恢复](https://docs.kleardata.ai/zh/api/errors) |

## 凭证与用量

这些 REST 配方仅支持 https://api.kleardata.ai。KLEARDATA_API_KEY 与
KLEARDATA_OAUTH_TOKEN_FILE 二选一，同时配置会被 Python / Node.js 配方拒绝。
付费请求不会自动刷新或重试；先用 OAuth 快速开始刷新，再恢复原任务。

API Key 的 /v1/usage 返回 Key 自身额度与用量，不是账户余额；OAuth 可读取授权账户的
余额与预留。输出缺失、任务处理中、明确空的成功页是不同结果，合法空页也可能收费。
详见[完整鉴权对比](../quickstarts/oauth.zh-CN.md)。

## 反馈可复现问题

使用[反馈模板](../.github/ISSUE_TEMPLATE/cookbook_issue.md)或
[创建 Cookbook Issue](https://github.com/Kleardata-ai/kleardata-cookbook/issues/new?template=cookbook_issue.md)，
提供配方路径、提交与运行时版本、最小脱敏命令、预期和实际结果、HTTP/退出状态及公开错误码。
说明是本地问题，还是在已授权的真实调用中观察到的问题。

GitHub Issue 为公开内容。移除 API Key、access/refresh token、Cookie、Authorization 头、
私密 URL 和真实个人数据，使用合成输入与脱敏请求引用。完整私密证据仅通过私密支持渠道提供，
不要为了提交反馈再次发起付费调用。
