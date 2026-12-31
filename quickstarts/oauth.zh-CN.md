# API Key 与 OAuth 程序接入

[English](oauth.md) · [REST 快速开始](rest.zh-CN.md) · [共用设置](../examples/README.zh-CN.md)

本仓库仅连接 **KlearData 生产**：`https://api.kleardata.ai`。
Python 3.12+ 与 Node.js 22+ 的业务配方支持 API Key 或 OAuth，二选一；同时配置会在本地拒绝。

## 如何选择

| 项目 | API Key | OAuth |
| --- | --- | --- |
| 适用场景 | 自己控制的服务端脚本、后台服务、CI | 需要用户授权的应用、个人授权连接 |
| 首次接入 | 在[控制台](https://dashboard.kleardata.ai/)创建 Key | 浏览器登录、同意授权；注册客户端本身不产生授权 |
| HTTP 鉴权 | `Authorization: Bearer <API_KEY>` | `Authorization: Bearer <ACCESS_TOKEN>` |
| 业务接口 | 同一套路径、参数、幂等与结果读取规则 | 同左 |
| 权限与限制 | 账户权限及 Key 范围、日限额等约束 | 账户订阅及授权连接范围、共享账户业务限额 |
| 费用 | 使用账户钱包；Key 的每日额度是预算 | 使用授权账户钱包；OAuth 不免除计费或预算确认 |
| `/v1/usage` | Key 自身额度、日用量及已记录调用；日余额不是账户余额 | 账户可用余额、钱包总额、预留、退款冻结及用量 |
| 凭证维护 | 保持有效并启用即可使用；无需刷新 | access token 到期后用 refresh token 刷新，并保存轮换后的整对令牌 |
| 撤销 | 控制台管理 Key | 撤销对应授权连接；参见正式指南 |

Key 适合受信任的服务端，OAuth 也不能把令牌放进公开前端。不要让用户提供自己的账户密码。
首次 OAuth 授权不是完全无人值守；服务支持授权码和 refresh token，不支持 `client_credentials` 或 Device Flow。

## API Key：直接运行配方

```sh
uv sync --frozen
unset KLEARDATA_OAUTH_TOKEN_FILE
export KLEARDATA_BASE_URL='https://api.kleardata.ai'
export KLEARDATA_API_KEY='<你的 KlearData API Key>'
```

随后按[任务示例](../examples/README.zh-CN.md)准备请求体和预算。配方里的 cURL 命令使用 API Key。
本仓库的 REST 变量统一使用 `KLEARDATA_` 前缀；从旧配方更新时也要更新自己的环境变量。
CLI 使用正式客户端自己的配置和变量，见 [CLI 指南](cli.zh-CN.md)。

## OAuth：先授权，再运行同一配方

在运行浏览器的本机执行，凭证保存到仓库外的私密目录。只选一种语言完成首次授权；两种实现共用文件格式。

```sh
uv sync --frozen
unset KLEARDATA_API_KEY
export KLEARDATA_BASE_URL='https://api.kleardata.ai'
export KLEARDATA_OAUTH_TOKEN_FILE="$HOME/.config/kleardata/cookbook-oauth.json"
```

Python：

```sh
uv run --frozen python examples/authentication/oauth/python/main.py
```

Node.js：

```sh
node examples/authentication/oauth/nodejs/main.mjs
```

首次运行会注册公开客户端，并提示打开 KlearData 授权链接；Python 也会尝试打开默认浏览器。
本机随机 `127.0.0.1` 端口等待回调，校验 `state`、唯一授权码和 PKCE S256，再交换令牌。
回调等待 180 秒，HTTP 请求超时 15 秒，不跟随重定向，不输出令牌或完整错误响应。

程序把 `client_id`、access/refresh token、有效期和 KlearData 来源写入权限为 `0600` 的文件，
使用原子替换保存整对令牌；不要上传文件、复制到 issue 或让多个进程同时刷新。
真实服务端应使用 HTTPS 回调、会话绑定、安全凭证库和串行刷新；本示例仅用于单进程本机接入。

令牌存在时再次运行同一命令，会在到期前 60 秒刷新，然后免费读取 `/v1/usage`，只输出四个余额字段。
余额读取遇到 401 时最多刷新并重读一次；其他错误直接停止。`balance` 是可用 Credits，
`wallet_balance` 是钱包总额，`reserved_balance` 是预留，`refund_holds` 是退款冻结；`total_credits` 是用量。

保持上述环境变量，即可运行任何现有 Python / Node.js 业务配方。它们直接读取文件中的 access token，
令牌过期会在提交前停止，**不会自动刷新并重发付费 POST**。先刷新凭证，再按原任务和原键恢复。
创建、查询和读取同一任务时保持同一授权连接，不用另一种凭证绕过原任务状态。

## 协议与失败恢复

端点来自[正式 OAuth 指南](https://docs.kleardata.ai/oauth)与
[公开元数据](https://api.kleardata.ai/.well-known/oauth-authorization-server)：
`/register`、`/authorize`、`/token`，公开客户端的鉴权方式是 `none`，无 client secret。
示例在首次授权时读取 `scopes_supported`，原样使用服务公布的唯一权限值；
缺失、格式无效或存在多个权限值时停止，由调用方核对权限，不自行猜测。REST 也使用
`resource=https://api.kleardata.ai/mcp`，不要改成业务接口路径。

`invalid_grant` 需要重新授权；`invalid_client` / `invalid_request` 先检查注册、回调、PKCE、resource 和表单编码。
交换授权码或刷新超时可能已消耗一次性凭证，不能盲目重试；保存新令牌失败时也必须停止，不能退回旧 refresh token。
确认需要重新授权后，把旧凭证文件移到私密备份位置，再运行示例。429 按 Retry-After 恢复，不无限重试。

[鉴权契约](https://docs.kleardata.ai/api/authentication) · [调用与费用](https://docs.kleardata.ai/api/calling) · [错误恢复](https://docs.kleardata.ai/api/errors)
