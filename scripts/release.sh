#!/usr/bin/env bash

set -euo pipefail

ROOT_DIR="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT_DIR"

REPOSITORY="github"
RELEASE_GITHUB_REPO="mixyoung/super-dev"
ALLOW_DIRTY=0
SKIP_PREFLIGHT=0
SKIP_BENCHMARK=0
PUSH_TAG=0
SKIP_PUBLISH=0
CREATE_GITHUB_RELEASE=0
USE_GENERATED_NOTES=0
RELEASE_NOTES_FILE=""
RELEASE_TITLE=""
YES=0
USE_UV=0

usage() {
    cat <<'EOF'
用法：./scripts/release.sh [选项]
默认只验证并准备本地制品，不创建标签或 GitHub Release。

  --repository github           仅支持 mixyoung/super-dev 的 GitHub Release
  --uv                          使用 uv 检查和构建，保留旧兼容入口选项
  --allow-dirty                 仅供本地调试，不能与标签或发布动作组合
  --skip-preflight              仅供本地调试，不能与标签或发布动作组合
  --skip-benchmark              仅供本地调试，不能与标签或发布动作组合
  --skip-publish                兼容旧参数：仅检查本地既有制品，不允许外部写入
  --push-tag                    单独授权创建并推送一个全新版本标签
  --github-release              创建全新 GitHub Release；必须同时指定 --push-tag
  --generate-notes              使用 GitHub 生成版本说明
  --notes-file <path>           使用指定的 Markdown 版本说明
  --title <text>                指定 GitHub Release 标题
  --yes                         跳过本次操作的交互确认，不绕过其他检查
  -h, --help                    显示帮助

本 fork 不支持 PyPI/TestPyPI 上传，也不读取其 Token。
已存在的标签、版本或 Release 均不会被更新或覆盖。
EOF
}

fail() { printf '[受阻（BLOCKED）] %s\n' "$*" >&2; exit 1; }

while [[ $# -gt 0 ]]; do
    case "$1" in
        --repository|--notes-file|--title)
            if [[ $# -lt 2 || -z "$2" || "$2" == --* ]]; then
                printf '[失败（FAIL）] %s 缺少参数\n' "$1" >&2
                exit 2
            fi
            case "$1" in
                --repository) REPOSITORY="$2" ;;
                --notes-file) RELEASE_NOTES_FILE="$2" ;;
                --title) RELEASE_TITLE="$2" ;;
            esac
            shift 2 ;;
        --allow-dirty) ALLOW_DIRTY=1; shift ;;
        --skip-preflight) SKIP_PREFLIGHT=1; shift ;;
        --skip-benchmark) SKIP_BENCHMARK=1; shift ;;
        --skip-publish) SKIP_PUBLISH=1; shift ;;
        --push-tag) PUSH_TAG=1; shift ;;
        --github-release) CREATE_GITHUB_RELEASE=1; shift ;;
        --generate-notes) USE_GENERATED_NOTES=1; shift ;;
        --yes) YES=1; shift ;;
        --uv) USE_UV=1; shift ;;
        -h|--help) usage; exit 0 ;;
        *) printf '[失败（FAIL）] 未知选项：%s\n' "$1" >&2; exit 2 ;;
    esac
done

# Validate the destination before invoking Python, Git, package tools or credentials.
if [[ "$REPOSITORY" != "github" ]]; then
    printf '[失败（FAIL）] 本 fork 仅支持 GitHub Release；禁止 PyPI/TestPyPI 上传。\n' >&2
    exit 2
fi
if [[ "$USE_GENERATED_NOTES" -eq 1 && -n "$RELEASE_NOTES_FILE" ]]; then
    fail "--generate-notes 与 --notes-file 不能同时使用。"
fi
if [[ -n "$RELEASE_NOTES_FILE" && ! -s "$RELEASE_NOTES_FILE" ]]; then
    fail "版本说明不存在或为空：$RELEASE_NOTES_FILE"
fi
EXTERNAL_ACTION=$((PUSH_TAG || CREATE_GITHUB_RELEASE))
if [[ "$EXTERNAL_ACTION" -eq 1 && $((ALLOW_DIRTY + SKIP_PREFLIGHT + SKIP_BENCHMARK + SKIP_PUBLISH)) -ne 0 ]]; then
    fail "调试或复用制品参数不能用于创建标签或正式发布。"
fi
if [[ "$CREATE_GITHUB_RELEASE" -eq 1 && "$PUSH_TAG" -ne 1 ]]; then
    fail "创建全新 Release 必须同时指定 --push-tag；不复用或覆盖已有版本标签。"
fi

if command -v python3 >/dev/null 2>&1; then
    PYTHON_BIN="python3"
elif command -v python >/dev/null 2>&1; then
    PYTHON_BIN="python"
else
    fail "未找到 Python。"
fi
if command -v uv >/dev/null 2>&1 && [[ -f "$ROOT_DIR/uv.lock" ]]; then USE_UV=1; fi
if [[ "$USE_UV" -eq 1 ]]; then command -v uv >/dev/null 2>&1 || fail "未找到 uv。"; fi
VERSION="$("$PYTHON_BIN" -c "from super_dev import __version__; print(__version__)")"
TAG="v${VERSION}"
BUILD_COMMIT="$(git rev-parse HEAD)"
BRANCH="$(git branch --show-current)"
WHEEL_PATH="dist/super_dev-${VERSION}-py3-none-any.whl"
SDIST_PATH="dist/super_dev-${VERSION}.tar.gz"

assert_snapshot() {
    [[ "$(git rev-parse HEAD)" == "$BUILD_COMMIT" ]] || fail "当前提交已变化，请重新验证。"
    if [[ "$ALLOW_DIRTY" -ne 1 && -n "$(git status --porcelain)" ]]; then
        fail "工作树不干净，不能作为正式发布依据。"
    fi
}

assert_new_destination() {
    [[ "$BRANCH" == "main" ]] || fail "正式版本只能从已合并的 main 发布。"
    command -v gh >/dev/null 2>&1 || fail "未找到 GitHub CLI。"
    local origin_url remote_main remote_tags release_tags count=0
    origin_url="$(git remote get-url origin)"
    case "$origin_url" in
        https://github.com/mixyoung/super-dev|https://github.com/mixyoung/super-dev.git|git@github.com:mixyoung/super-dev.git) ;;
        *) fail "origin 不是已授权的 mixyoung/super-dev，拒绝推送。" ;;
    esac
    remote_main="$(git ls-remote origin refs/heads/main)" || fail "无法核对远端主线。"
    [[ "${remote_main%%[[:space:]]*}" == "$BUILD_COMMIT" ]] || fail "当前提交尚未合入远端 main。"
    if git show-ref --verify --quiet "refs/tags/$TAG"; then fail "本地版本标签已经存在，禁止覆盖：$TAG"; fi
    remote_tags="$(git ls-remote --tags origin "refs/tags/$TAG" "refs/tags/$TAG^{}")" || fail "无法核对远端标签。"
    [[ -z "$remote_tags" ]] || fail "远端版本标签已经存在，禁止覆盖：$TAG"
    release_tags="$(gh release list --repo "$RELEASE_GITHUB_REPO" --limit 1000 --json tagName --jq '.[].tagName')" || fail "无法核对已有 Release，不执行外部写入。"
    while IFS= read -r existing; do
        [[ -z "$existing" ]] && continue
        count=$((count + 1))
        [[ "$existing" != "$TAG" ]] || fail "Release 已存在，禁止更新或覆盖：$TAG"
    done <<< "$release_tags"
    [[ "$count" -lt 1000 ]] || fail "Release 列表达到检查上限，需人工核对后采用明确的新版本。"
}

assert_snapshot
if [[ "$EXTERNAL_ACTION" -eq 1 ]]; then assert_new_destination; fi
printf '[信息] 准备 %s，目标 %s，提交 %s\n' "$VERSION" "$RELEASE_GITHUB_REPO" "$BUILD_COMMIT"
if [[ "$YES" -ne 1 ]]; then
    read -r -p "继续本次准备/明确指定的发布动作？(y/N): " confirm
    if [[ "${confirm,,}" != "y" ]]; then printf '已取消。\n'; exit 0; fi
fi

if [[ "$SKIP_PUBLISH" -eq 1 ]]; then
    printf '[信息] 兼容模式：仅检查既有本地制品，不发布。\n'
else
    if [[ "$SKIP_PREFLIGHT" -ne 1 ]]; then
        # Package checks run immediately below; no package check is omitted overall.
        PREFLIGHT_ARGS=("./scripts/preflight.sh" "--skip-package")
        if [[ "$USE_UV" -eq 1 ]]; then PREFLIGHT_ARGS+=("--uv"); fi
        if [[ "$ALLOW_DIRTY" -eq 1 ]]; then PREFLIGHT_ARGS+=("--allow-dirty"); fi
        if [[ "$SKIP_BENCHMARK" -eq 1 ]]; then PREFLIGHT_ARGS+=("--skip-benchmark"); fi
        "${PREFLIGHT_ARGS[@]}"
    fi
    if [[ "$USE_UV" -eq 1 ]]; then
        uv build
        uvx twine check --strict "$WHEEL_PATH" "$SDIST_PATH"
    else
        "$PYTHON_BIN" -m build
        "$PYTHON_BIN" -m twine check --strict "$WHEEL_PATH" "$SDIST_PATH"
    fi
fi
assert_snapshot
"$PYTHON_BIN" scripts/check_release_artifacts.py --project-dir "$ROOT_DIR" --version "$VERSION" --commit "$BUILD_COMMIT"

if [[ "$EXTERNAL_ACTION" -eq 1 ]]; then
    # Recheck after the long-running validation/build window, before any tag push.
    assert_snapshot
    assert_new_destination
    "$PYTHON_BIN" scripts/check_release_artifacts.py --project-dir "$ROOT_DIR" --version "$VERSION" --commit "$BUILD_COMMIT" --verify
    git tag -a "$TAG" "$BUILD_COMMIT" -m "Release ${VERSION}"
    git push origin "refs/tags/$TAG"
    [[ "$(git rev-list -n 1 "$TAG")" == "$BUILD_COMMIT" ]] || fail "标签提交不匹配；停止，不自动重试发布。"
    REMOTE_TAG="$(git ls-remote --tags origin "refs/tags/$TAG^{}")"
    [[ "${REMOTE_TAG%%[[:space:]]*}" == "$BUILD_COMMIT" ]] || fail "远端标签提交不匹配；停止，不自动重试发布。"
fi

if [[ "$CREATE_GITHUB_RELEASE" -eq 1 ]]; then
    assert_snapshot
    "$PYTHON_BIN" scripts/check_release_artifacts.py --project-dir "$ROOT_DIR" --version "$VERSION" --commit "$BUILD_COMMIT" --verify
    ASSETS=("$WHEEL_PATH" "$SDIST_PATH" "dist/SHA256SUMS.txt" "dist/release-artifacts.json")
    CREATE_ARGS=("$TAG" "--verify-tag" "--target" "$BUILD_COMMIT" "--title" "${RELEASE_TITLE:-$TAG}")
    if [[ -n "$RELEASE_NOTES_FILE" ]]; then CREATE_ARGS+=("--notes-file" "$RELEASE_NOTES_FILE"); else CREATE_ARGS+=("--generate-notes"); fi
    # A concurrent existing Release causes failure; never edit/upload --clobber.
    gh release create "${CREATE_ARGS[@]}" "${ASSETS[@]}" --repo "$RELEASE_GITHUB_REPO"
    if [[ -f ".super-dev/workflow-state.json" ]]; then
        OBSERVATION_ARGS=(
            "-m" "super_dev.release_observation" "--project-dir" "."
            "--target-version" "$VERSION" "--tag" "$TAG"
            "--repository" "$RELEASE_GITHUB_REPO" "--target-sha" "$BUILD_COMMIT"
            "--release-url" "https://github.com/${RELEASE_GITHUB_REPO}/releases/tag/${TAG}"
            "--source" "scripts/release.sh"
        )
        for asset in "${ASSETS[@]}"; do OBSERVATION_ARGS+=("--asset" "$asset"); done
        if ! "$PYTHON_BIN" "${OBSERVATION_ARGS[@]}"; then
            fail "GitHub Release 已成功，但本地发布事实记录失败。请先只读核对，不要直接重发。"
        fi
    fi
    printf '[通过（PASS）] 已创建全新 GitHub Release：%s\n' "$TAG"
else
    printf '[通过（PASS）] 本地制品已检查；没有发布 GitHub Release。\n'
fi
