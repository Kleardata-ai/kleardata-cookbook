# 抖音配方：设置与恢复

[English](README.md) · [Cookbook](../../README.zh-CN.md) · [关键词→视频](keyword_to_video/README.zh-CN.md)

最新：[2026-12-30 KlearData 生产真实验收](../../docs/acceptance/social-oauth-live-2026-12-30.md)。

本组采用公开的**抖音视频搜索 v1、视频详情 v1**，不使用 TikTok 或小红书的参数与接口。
Python 3.12+（httpx）、Node.js 22+（原生 fetch）共用 examples/_shared/ 的现有请求逻辑，
请下载整个仓库并在根目录执行。

```sh
uv sync --frozen
export KLEARDATA_BASE_URL='https://api.kleardata.ai'
export KLEARDATA_API_KEY='<你的 KlearData API Key>'
```

这里显式选择 **KlearData 生产**，不能静默替换其他服务的凭据。真实数据和密钥不入库。

Python / Node.js 也支持 OAuth，见[鉴权对比与完整授权代码](../../quickstarts/oauth.zh-CN.md)。cURL 示例使用 API Key。

## 一个逻辑请求保留一个原键

仅为新请求生成并保存一个键，按运行时选一种命令：

```sh
REQUEST_KEY="$(python3 -c 'import uuid; print(uuid.uuid4())')"
```

```sh
REQUEST_KEY="$(node --input-type=module -e 'import { randomUUID } from "node:crypto"; console.log(randomUUID())')"
```

每次采购只用一个客户端，重放保留同一请求体与原键。改变能力、输入或页面时单独确认预算与新键，
不换键绕过未知状态。两个客户端完整响应输出至 stdout，诊断写 stderr，130 秒请求截止，
不自动重试或轮询。

| 退出码 | 含义 |
| --- | --- |
| 0 | HTTP 200、能力/请求身份及费用在上限内 |
| 1 | 本地拒绝或 API 非 200/202 响应，读取实际指引 |
| 2 | 待完成、传输结果未知或元数据不可确认 |

示例搜索上限 17 Credits，详情上限 8 Credits；不是单价或采购授权，以当前账户权限、价格为准。
合法空页也可能收费，成功外层响应不证明所有业务字段完整。

## 待完成与已保存结果

202 时保留原 job_id、status_url 和等待提示，先读原结果，不直接进入详情、重新搜索或切版本。
这两个能力保存结果都通过 GET /v1/native/results/{query_id} 读取。
使用原 `job_id`；成功响应的 `meta.request_id` 若带展示标签，保留从 `nsearch_` 开始的
完整原生 ID，只省略前面的标签。保存的完整响应保持原样。

```sh
RESULT_ID='<原始 nsearch_ 任务 ID>'
RESULT_PATH="$(python3 -c 'import sys; from urllib.parse import quote; print(quote(sys.argv[1], safe=""))' "$RESULT_ID")"
curl --silent --show-error --fail-with-body --max-time 30 \
  "$KLEARDATA_BASE_URL/v1/native/results/$RESULT_PATH" \
  --header "Authorization: Bearer $KLEARDATA_API_KEY" \
  --output examples/douyin/saved-result.json \
  --write-out '%{stderr}HTTP %{http_code}\n'
```

保留旧结果时选择新输出名，重定向和 cURL 输出可覆盖本地文件。读取结果不购买新页。
超时不证明未执行或未扣费，按实际 code、hint、next_action 与返回的等待证据处理。
终态失败仍会重放原结果，不自动用新键重发。

另行授权分页时，只将非空 meta.next_input 的**整个对象**复制为新 input，单独确认预算并用新键，
保留关键词、筛选和所有游标字段；不混用小红书或 TikTok 的续页输入。
默认流程止于一页搜索和一条选中详情。

[完整关键词流程](keyword_to_video/README.zh-CN.md)还可从保存结果生成本地快照 CSV 与选题材料。

## 验证状态

[离线验证](../../docs/acceptance/douyin-offline-2026-12-29.md)仅使用合成 HTTP。
[搜索](https://docs.kleardata.ai/zh/capabilities/native-http%3Asocial.douyin.video.search)、
[详情](https://docs.kleardata.ai/zh/capabilities/native-http%3Asocial.douyin.video.detail)和
[调用规则](https://docs.kleardata.ai/zh/api/calling)核对日期为 2026-12-29。
离线结果不证明实时取数、整个平台覆盖或 AI 客户端连接。
