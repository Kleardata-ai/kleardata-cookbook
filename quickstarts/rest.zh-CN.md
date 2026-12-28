# REST 快速开始

[English](rest.md) · [Cookbook](../README.zh-CN.md)

编写程序或验证单个 HTTP 请求时使用 REST。本仓库示例默认连接
**KlearData 生产**：`https://api.kleardata.ai`。

## 无需 Key 查看能力

使用 cURL 7.76+ 读取公开能力目录：

```sh
export KLEARDATA_BASE_URL='https://api.kleardata.ai'
curl --silent --show-error --fail-with-body --max-time 30 \
  "$KLEARDATA_BASE_URL/v1/public/capabilities?view=reference"
```

此读取匿名、免费。按目录中的文档链接了解能力并检查入口状态；列出能力不代表账户已获执行权限。

## 完成一次任务

在[控制台](https://dashboard.kleardata.ai/)创建自己的 API Key，再打开
[关键词到评论流程](../examples/xiaohongshu/keyword_to_comments/README.zh-CN.md)，
选择 Python、Node.js 或 cURL。配方提供显式预算、幂等键、完整响应保存和异步结果读取说明。

该流程已完成指定版本的[真实验收](../docs/acceptance/xiaohongshu-2026-12-28.md)。成功的空页也可能收费；
同一逻辑请求使用原输入和原键，新页面使用新键并单独确认预算。

KlearData 用户显式选择自己的服务地址与匹配凭据；示例不会自动切换地址。
程序 OAuth 接入见[正式授权指南](https://docs.kleardata.ai/oauth)。

## 契约与验收

- [鉴权](https://docs.kleardata.ai/api/authentication)
- [调用与费用](https://docs.kleardata.ai/api/calling)
- [错误恢复](https://docs.kleardata.ai/api/errors)

真实验收记录服务、日期、能力、运行时版本和实际结果；凭据与真实评论内容不入库。
