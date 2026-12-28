# CLI 快速开始

[English](cli.md) · [Cookbook](../README.zh-CN.md)

用终端发现能力、管理任务，无需先配置 MCP。KlearData 的命令名仍为 `kleardata`。

## 安装当前服务发布的客户端

按[正式 CLI 安装指南](https://docs.kleardata.ai/cli)取得当前服务发布的 wheel 文件名与
SHA-256，校验后按指南安装。Cookbook 不另行钉一套客户端版本，也不推荐未经核实的同名 PyPI 包。

## 检查连接

安装后，以下命令显式选择 **KlearData 生产**，通过隐藏提示输入 API Key：

```sh
export KLEARDATA_BASE_URL='https://api.kleardata.ai'
kleardata --version
kleardata --help
kleardata login --auth api-key --base-url "$KLEARDATA_BASE_URL"
kleardata auth status --json
kleardata discover --json
```

在隐藏提示中输入自己的 KlearData Key。`auth status` 检查连接，`discover` 查看当前账号能力，
以上命令不提交付费数据任务。也可按正式指南选择客户端原生 OAuth；已注入的
`KLEARDATA_API_KEY` 优先于保存的登录状态。

## 继续具体任务

提交前阅读 `kleardata run --help` 与发现返回的输入 schema。
REST 配方中的能力不自动等于 CLI Task 能力，使用发现实际返回的标识。
恢复时保留原幂等键和任务引用；换键不能证明未知执行未发生。

文档依据核对日期：2026-12-28。本仓库未重新实测 CLI 安装、登录和业务任务；
实际命令以当前服务发布的配套客户端和已启用路由为准。
