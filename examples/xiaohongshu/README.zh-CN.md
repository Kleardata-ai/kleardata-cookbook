# 小红书配方：运行与恢复

[English](README.md) · [Cookbook](../../README.zh-CN.md) · [完整流程](keyword_to_comments/README.zh-CN.md)

想先不登录试跑？从[合成评论→CSV→证据分析](comments_to_insights/README.zh-CN.md)开始。
只需 Python 3.12+ 标准库，提供对应语言的输入、结果与截图，不调用 API。

所有示例从**仓库根目录**运行，Python 才能导入共享调用代码。
Python 3.12+ 使用 httpx；Node.js 22+ 使用原生 fetch。
请克隆或下载整个仓库，单个入口脚本依赖 `examples/_shared/`。

```sh
uv sync --frozen
export KLEARDATA_BASE_URL='https://api.kleardata.ai'
export KLEARDATA_API_KEY='<你的 KlearData API Key>'
```

示例仅连接 **KlearData 生产**，不提交凭据或私密结果。

## 固定版本

本流程固定使用**搜索 v2、详情 v2、评论 v1**。共享客户端检查对应 HTTP 版本和精确
`meta.api_name`，不自动切换版本。`data_projection_version=business-data-v1` 描述业务封装，
不等于 HTTP 接口版本。三者的保存结果统一通过 `/v1/native/results/{query_id}` 读取。

Python / Node.js 也支持 OAuth，见[鉴权对比与完整授权代码](../../quickstarts/oauth.zh-CN.md)。cURL 示例使用 API Key。

## 一次逻辑请求，保留一个键

每篇配方都有合成请求文件，首次复制为 `request.json`，替换必填占位符并确认 `max_credits`。
示例的 8 Credits 是预算上限，不是固定价格承诺，实际价格以正式文档为准。

只为**新的逻辑请求**生成新幂等键，将其与该请求一起保留。按本机运行时选择一个命令：

```sh
REQUEST_KEY="$(python3 -c 'import uuid; print(uuid.uuid4())')"
```

```sh
REQUEST_KEY="$(node --input-type=module -e 'import { randomUUID } from "node:crypto"; console.log(randomUUID())')"
```

同一请求选择 Python 或 Node.js 之一；原输入重放沿用原键。
修改输入、切换接口或请求下一页需新键与对应预算。恢复中不重新生成键。
`>` 会覆盖已有本地文件，保留旧响应时应使用新的输出文件名。

## 看懂退出码

| 退出码 | 含义 |
| --- | --- |
| `0` | HTTP 200，能力与请求身份符合预期，实际费用未超过显式预算 |
| `1` | 本地配置/输入无效或非 200/202 响应，按保存的响应与错误指引处理 |
| `2` | 等待、网络结果未知或响应无法确认，保留原输入与原键 |

每次只发一个 POST，总等待上限 130 秒；完整响应写 stdout，自身诊断写 stderr。
不自动轮询、翻页、重试或新增付费执行。合法空页也可能收费。
客户端检查传输元数据，不证明业务数据完整性。

## 等待与保存结果读取

HTTP 202 时保留原 `job_id`、`status_url` 并遵守等待指引；结果未确认时停止流程，不进入下一步。
保存结果通过 `GET /v1/native/results/{query_id}` 读取，使用原 `job_id`。
成功响应的 `meta.request_id` 若带展示标签，保留从 `nsearch_` 开始的完整原生 ID，
只省略前面的标签；保存的完整响应保持原样。然后用一种运行时对原始 ID 编码：

```sh
RESULT_ID='<原始 nsearch_ 任务 ID>'
RESULT_PATH="$(python3 -c 'import sys; from urllib.parse import quote; print(quote(sys.argv[1], safe=""))' "$RESULT_ID")"
```

```sh
RESULT_ID='<原始 nsearch_ 任务 ID>'
RESULT_PATH="$(node -e 'process.stdout.write(encodeURIComponent(process.argv[1]))' "$RESULT_ID")"
```

`saved-result.json` 已有有用内容时，先改为新的本地文件名：

```sh
curl --silent --show-error --fail-with-body --max-time 30 \
  "$KLEARDATA_BASE_URL/v1/native/results/$RESULT_PATH" \
  --header "Authorization: Bearer $KLEARDATA_API_KEY" \
  --output examples/xiaohongshu/saved-result.json \
  --write-out '%{stderr}HTTP %{http_code}\n'
```

读取结果不创建新的取数请求。超时不证明原执行或收费未发生；按 `error.code`、`hint`、
`next_action` 与服务实际提供的 `Retry-After` 处理，不仅凭 HTTP 状态充值、重新授权或重发。
终态失败使用原键仍重放同一结果。

## 分页与验证状态

接口返回非 null 的 `meta.next_input` 时，将**整个对象**复制为下一次 `input`，确认该页预算并生成新键。
null 表示未提供经校验的下一页，不能从业务数据的原始 token 拼造 cursor。
单页不代表平台完整覆盖。

2026-12-28 已核对 KlearData 生产公开文档。入库样例为合成数据，[真实验收回执](../../docs/acceptance/xiaohongshu-2026-12-28.md)单独记录了一页流程，
不把离线测试当作线上验收。
正式规则见[鉴权](https://docs.kleardata.ai/api/authentication)、
[调用与费用](https://docs.kleardata.ai/api/calling)和[错误恢复](https://docs.kleardata.ai/api/errors)。

评论 v1 于 2026-12-29 实际通过首屏与第二页验证；完整准备、调用和逐页 CSV 步骤见
[评论配方](note_comments/README.zh-CN.md#显式继续第二页)，结果与费用见[两页回执](../../docs/acceptance/xiaohongshu-comments-pagination-2026-12-29.md)。
每页仍单独确认预算并生成新键；此结果不验证全部可达分页。

评论第三页于 2026-12-29 另行通过验证，见[有界分页步骤](pagination/README.zh-CN.md)
与[第三页回执](../../docs/acceptance/xiaohongshu-comments-page3-2026-12-29.md)。
