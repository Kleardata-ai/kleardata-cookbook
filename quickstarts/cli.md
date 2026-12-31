# CLI quickstart

[简体中文](cli.zh-CN.md) · [Cookbook](../README.md)

Use the terminal client when you want discovery and task management without
configuring MCP.

## Install the service's published client

Follow the [official CLI installation guide](https://docs.kleardata.ai/cli).
Obtain the current wheel filename and SHA-256 from the selected service's published
materials, verify the download, and install it as documented. The cookbook does
not pin a second client release or recommend an unverified namesake PyPI package.

## Check the connection

Use the executable name and configuration documented for the installed release;
this repository does not ship or rename that client.

1. Check the installed version and built-in help.
2. Select **KlearData production**, `https://api.kleardata.ai`, and sign in with
   the client's hidden API-key prompt or its documented OAuth flow.
3. Check authentication status and discover the current account's capabilities
   before submitting a business task.

Keep credentials in the client's private storage. Its configuration is separate
from the `KLEARDATA_` variables used by this repository's REST recipes.

## Continue with a task

Inspect the installed client's task help and discovered input schema before submitting.
A cookbook REST operation is not automatically a CLI Task operation: use the
identifier actually returned by discovery. Retain the original key and task
reference during recovery; a new key does not make an uncertain execution safe.

Documentation source checked: 2026-12-28. CLI installation/login and business task
execution have not been revalidated from this cookbook. Pair the installed client
with the selected service's published version and enabled routes.
