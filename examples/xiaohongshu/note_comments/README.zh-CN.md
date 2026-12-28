# 小红书笔记评论 API：Python、Node.js 与 cURL 示例

[English](README.md) · [Cookbook](../../../README.zh-CN.md) · [正式接口文档](https://docs.kleardata.ai/capabilities/native-http%3Asocial.xhs.note.comments)

通过 KlearData 获取一篇小红书笔记的一页一级评论，保留完整 JSON 响应。
评论下的回复属于另一个接口，本示例不自动获取。

**验证状态：离线测试通过，真实调用待验收。** 响应文件是合成数据，
不能证明接口当前可用；真实成功调用、成功后的同键重放与结果读取仍待验收。

| 项目 | 内容 |
| --- | --- |
| 接口 | `POST /v1/native/social/xhs/notes/comments` |
| 能力标识 | `social.xhs.note.comments` |
| 默认服务 | `https://api.kleardata.ai` |
| Python | 3.12+，`httpx>=0.28,<1` |
| Node.js | 22+，原生 `fetch`，无需 npm 依赖 |
| 请求范围 | 一页；不自动重试或翻页 |

## 准备请求

在 [KlearData 控制台](https://dashboard.kleardata.ai/)创建自己的 API Key，
确认账户余额、Key 限额及接口权限。
[公开目录](https://api.kleardata.ai/v1/public/capabilities?view=reference)列出接口，
不代表当前账户已获执行权限。

从仓库根目录执行：

```sh
cd examples/xiaohongshu/note_comments
export KLEARDATA_BASE_URL='https://api.kleardata.ai'
export KLEARDATA_API_KEY='<你的 API Key>'
cp request.example.json request.json
```

环境变量沿用 `KLEARDATA_` 前缀。KlearData 用户可显式配置
`KLEARDATA_BASE_URL=https://api.kleardata.ai`，使用该服务自己的 Key；
脚本不会切换服务，也不跟随 HTTP 重定向。

编辑 `request.json`，把 `REPLACE_WITH_YOUR_NOTE_ID` 替换为你有权获取的笔记 ID。
完整笔记链接中 `/explore/` 后、`?` 前的一段通常是 ID；短链接不能直接当作 ID。

`max_credits: 8` 是显式的**单次预算上限，不是固定单价承诺**。
执行前确认当前价格与账户适用规则。成功的一页按服务契约计费，合法空页也收费。

新逻辑请求可用下方 Python 命令生成幂等键；仅使用 Node.js 时，使用 Node.js 小节中的原生命令。
生成后保留原值：

```sh
REQUEST_KEY="$(python3 -c 'import uuid; print(uuid.uuid4())')"
```

同一请求的恢复或重放保留原键和原请求体；修改输入或请求下一页属于新请求，
需要新键和相应预算。

## Python

安装 [uv](https://docs.astral.sh/uv/) 后，在本示例目录执行：

```sh
uv run --no-project --with 'httpx>=0.28,<1' python python/main.py \
  --input request.json --idempotency-key "$REQUEST_KEY" > page1.json
```

已安装 httpx 时，可换为 `python3 python/main.py` 并保留相同参数。
完整响应写入标准输出，状态提示写入标准错误。脚本只发送一次 POST，总等待最多 130 秒。

| 退出码 | 含义 |
| --- | --- |
| `0` | HTTP 200，能力、请求身份与结算费用通过基本检查，费用未超过显式预算 |
| `1` | 本地配置无效或返回非 200/202 状态，先检查保存的响应 |
| `2` | 任务待完成、网络结果未知或响应无法确认，保留原请求身份 |

## Node.js

需要 Node.js 22+，使用原生 `fetch`，无需安装 npm 依赖。在同一配方目录，
新请求先生成幂等键再运行；恢复或重放时跳过生成步骤，沿用原值：

```sh
REQUEST_KEY="$(node --input-type=module -e 'import { randomUUID } from "node:crypto"; console.log(randomUUID())')"
node nodejs/main.mjs --input request.json --idempotency-key "$REQUEST_KEY" > page1.json
```

同一逻辑请求选择一种客户端。Node.js 的退出码、预算、130 秒总等待上限和不自动重试、
不跟随重定向行为与 Python 一致。两者共用 JSON 样例和 HTTP 状态测试场景，分别执行离线测试。

## cURL

也可用 cURL 7.76+。三种客户端任选其一；重放同一逻辑请求时使用原键和原请求体。

```sh
curl --silent --show-error --fail-with-body --max-time 130 \
  --request POST "$KLEARDATA_BASE_URL/v1/native/social/xhs/notes/comments" \
  --header "Authorization: Bearer $KLEARDATA_API_KEY" \
  --header "Idempotency-Key: $REQUEST_KEY" \
  --header 'Content-Type: application/json' \
  --data-binary @request.json \
  --dump-header page1-curl.headers --output page1-curl.json \
  --write-out '%{stderr}HTTP %{http_code}\n'
```

cURL 使用自己的退出码；HTTP 202 仍需读取原任务结果，不表示数据已经就绪。

## 理解结果与续页

[`response.example.json`](response.example.json) 是合成的结构示例，不含真实用户评论，
也不代表任何笔记的实时结果或完整覆盖。

- `data.data.comments`：此结构示例中的一级评论数组，字段可能缺失或为 null。
  脚本保留完整业务响应，不重新裁剪或改写字段。
- `meta.api_name`、`meta.request_id`：能力与业务请求标识。
- `meta.credits_charged`：实际结算 Credits；合成文件中的数值仅作示意。
- `meta.next_input`：经校验的下一页完整输入，或 null。
- `X-KlearData-Request-ID`：单次 HTTP 尝试的标识，与业务请求标识不同。

空评论数组可以是合法的已收费结果，不能仅凭空数组判断失败。必须同时检查 HTTP 状态、
元数据和业务数据。一页评论也不代表笔记全部评论。

`meta.next_input` 为非空对象时，把**整个对象**复制到 `next-request.json` 的 `input`，
为该页设置预算，生成新键并单独保存响应，例如 `page2.json`。
`next_input` 为 null 时停止；不要从业务数据里的原始 token 拼造 cursor。

## 等待与恢复

HTTP 202 时保留 `job_id` 和 `status_url`，按返回指引读取原结果。
保存结果的读取入口为 `GET /v1/native/results/{query_id}`，使用原 `job_id`
或成功响应的 `meta.request_id`。读取结果不等于请求下一页。

把原业务请求标识填入命令；发送凭据时始终使用已配置的服务地址：

先设置原标识，再选择一种运行时进行路径编码：

```sh
RESULT_ID='<原业务请求标识>'
```

Python：

```sh
RESULT_PATH="$(python3 -c 'import sys; from urllib.parse import quote; print(quote(sys.argv[1], safe=""))' "$RESULT_ID")"
```

Node.js（不依赖 Python）：

```sh
RESULT_PATH="$(node -e 'process.stdout.write(encodeURIComponent(process.argv[1]))' "$RESULT_ID")"
```

读取已保存结果：

```sh
curl --silent --show-error --fail-with-body --max-time 30 \
  "$KLEARDATA_BASE_URL/v1/native/results/$RESULT_PATH" \
  --header "Authorization: Bearer $KLEARDATA_API_KEY" \
  --dump-header saved-result.headers --output saved-result.json \
  --write-out '%{stderr}HTTP %{http_code}\n'
```

任务仍在等待时，遵守返回的等待指引并沿用原身份。超时不等于原请求未执行或未收费。
按 `error.code`、`hint`、`next_action` 处理，保留原键，不自动重新提交。
只在服务返回 `Retry-After` 时采用该等待值。
终态失败使用原键仍回放原结果；重新付费执行需新键和已确认的预算。
不要只根据 HTTP 状态推断需要充值或重新授权。

完整规则见[鉴权](https://docs.kleardata.ai/api/authentication)、
[调用与费用](https://docs.kleardata.ai/api/calling)和
[错误恢复](https://docs.kleardata.ai/api/errors)。
