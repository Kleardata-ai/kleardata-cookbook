# CLI quickstart

[简体中文](cli.zh-CN.md) · [Cookbook](../README.md)

Use the terminal client when you want discovery and task management without
configuring MCP. The command name remains `kleardata` for KlearData.

## Install the service's published client

Follow the [official CLI installation guide](https://docs.kleardata.ai/cli).
Obtain the current wheel filename and SHA-256 from the selected service's published
materials, verify the download, and install it as documented. The cookbook does
not pin a second client release or recommend an unverified namesake PyPI package.

## Check the connection

After installation, these commands select **KlearData production** and use the
native hidden API-key prompt:

```sh
export KLEARDATA_BASE_URL='https://api.kleardata.ai'
kleardata --version
kleardata --help
kleardata login --auth api-key --base-url "$KLEARDATA_BASE_URL"
kleardata auth status --json
kleardata discover --json
```

Enter your own KlearData API key in the hidden prompt. `auth status` checks the
connection; `discover` lists capabilities for the current account. Neither example
submits a billable data task. Use the guide's native OAuth path when preferred;
explicitly injected `KLEARDATA_API_KEY` takes precedence over saved login state.

## Continue with a task

Inspect `kleardata run --help` and the discovered input schema before submitting.
A cookbook REST operation is not automatically a CLI Task operation: use the
identifier actually returned by discovery. Retain the original key and task
reference during recovery; a new key does not make an uncertain execution safe.

Documentation source checked: 2026-12-28. CLI installation/login and business task
execution have not been revalidated from this cookbook. Pair the installed client
with the selected service's published version and enabled routes.
