#!/usr/bin/env bash

set -euo pipefail

ROOT_DIR="$(cd "$(dirname "$0")/.." && pwd)"
printf '[信息] publish.sh 是兼容入口，已统一到 GitHub-only release.sh。\n'
printf '[信息] 默认仅准备本地制品，不上传 PyPI/TestPyPI，也不读取其凭据。\n'
exec bash "$ROOT_DIR/scripts/release.sh" "$@"
