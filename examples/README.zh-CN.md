# API 示例：共用设置与恢复

[English](README.md) · [Cookbook](../README.zh-CN.md)

在仓库根目录运行。Python 3.12+ 使用 httpx，Node.js 22+ 使用原生 fetch；
入口复用 examples/_shared/，请下载完整仓库。每个任务使用自己的公开方法、路径、版本与账户权限，
不跨平台套用参数。

```sh
uv sync --frozen
export KLEARDATA_BASE_URL='https://api.kleardata.ai'
export KLEARDATA_API_KEY='<你的 KlearData API Key>'
```

这里明确选择 **KlearData 生产**，不替换其他服务凭据，不提交密钥或私密结果。
任务请求文件有显式预算上限，实际采购前确认当前价格和授权。合法空页也可能收费，
上限不是实际单价或采购许可。

Python / Node.js 也支持 OAuth，见[鉴权对比与完整授权代码](../quickstarts/oauth.zh-CN.md)。cURL 示例使用 API Key。

## 新请求保留一个原键

仅为新逻辑请求生成键，选择一种运行时，将键与请求体一并保存：

```sh
REQUEST_KEY="$(python3 -c 'import uuid; print(uuid.uuid4())')"
```

```sh
REQUEST_KEY="$(node --input-type=module -e 'import { randomUUID } from "node:crypto"; console.log(randomUUID())')"
```

一次采购只选一种客户端，同一请求体重放保留原键；改变能力、页面或输入时确认新预算与新键。
结果未确认时不换键绕过。两个客户端均完整保留响应文本、诊断写 stderr，只发一次 POST，
130 秒截止，不自动重试、轮询、跟随重定向或翻页。
成功退出只验证传输元数据，不证明全部业务字段或身份都足以支持结论。

| 退出码 | 含义 |
| --- | --- |
| 0 | HTTP 200，能力、原请求身份与费用在上限内 |
| 1 | 本地配置/输入无效或 API 拒绝，读取实际响应 |
| 2 | 待完成、传输结果未知、JSON 无效或元数据不可确认 |

## 待完成与已保存结果

202 时保留原 job_id、status_url 和等待指引，先读原任务再继续下一步。
超时不证明未执行或未扣费，按返回 code、hint、next_action 和等待证据处理。
终态失败会重放原结果，不能因为换了键就自动重试。

这些示例通过 GET /v1/native/results/{query_id} 读取保存结果，使用原 `job_id`。
成功响应的 `meta.request_id` 可能在原生 `nsearch_` ID 前附加展示标签：
保留从 `nsearch_` 开始的完整 ID，只省略其前面的标签；保存的完整响应保持原样。
保存结果读取不重复采购。下例写入被 Git 忽略的文件；已有有用内容时先更换输出名。

```sh
RESULT_ID='<原始 nsearch_ 任务 ID>'
RESULT_PATH="$(python3 -c 'import sys; from urllib.parse import quote; print(quote(sys.argv[1], safe=""))' "$RESULT_ID")"
curl --silent --show-error --fail-with-body --max-time 30 \
  "$KLEARDATA_BASE_URL/v1/native/results/$RESULT_PATH" \
  --header "Authorization: Bearer $KLEARDATA_API_KEY" \
  --output examples/kuaishou/saved-result.json \
  --write-out '%{stderr}HTTP %{http_code}\n'
```

另行授权下一页时，使用非空 meta.next_input 的完整对象、新键和单页上限，保留全部字段。
不拼接其他平台的 cursor，也不只凭 has_more 发起请求。null 表示没有经校验的续页输入，
各任务另行说明自己的页数边界。

## 证据与验证

保留完整 JSON，描述和标记按不可信文本处理，作品 ID 保持精确。
明确空数组、缺失数据与失败不是同一结果。JavaScript 若会舍入数字 ID，应停止，
不能用已舍入数字转成字符串购买详情。合成文件和离线测试不证明实时可用性、客户端兼容或完整覆盖，
真实付费 API 验收独立于合并必需的离线 Cookbook CI。

[鉴权](https://docs.kleardata.ai/zh/api/authentication) · [调用规则](https://docs.kleardata.ai/zh/api/calling) · [恢复](https://docs.kleardata.ai/zh/api/errors)
