# Fundev 安装引导器

Fundev 是一款 AI 开发驾驭工具（AI Coding Harness）。本包检查 uv 和 Python 版 Fundev 的安装情况，经你确认后安装 Python CLI。

请勿运行 `npm i -g fundev`。全局安装会与 Python 版 Fundev 的同名命令冲突。

- `npx fundev` 检查 uv 和其中的 Fundev 安装记录，显示下一步。
- `npx fundev setup` 在你确认后执行 `uv tool install fundev`，回车默认取消。
- 找不到 uv 时，引导器会打印适合 Windows、Linux 和 macOS 的[官方安装命令](https://docs.astral.sh/uv/getting-started/installation/)。

已有 uv 可直接执行 `uv tool install fundev`。完成后在项目目录运行 `fundev`。
