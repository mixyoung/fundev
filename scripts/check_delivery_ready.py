#!/usr/bin/env python3
"""
交付包门禁检查工具

用途：
1. 校验当前项目 output/delivery 下最新 manifest 是否为 ready
2. 通过 --smoke 在临时目录执行一次离线 pipeline，验证交付链路端到端可用
"""

from __future__ import annotations

import argparse
import json
import os
import shutil
import sys
import tempfile
import uuid
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))


def _latest_manifest(project_dir: Path) -> Path:
    delivery_dir = project_dir / "output" / "delivery"
    candidates = sorted(
        delivery_dir.glob("*-delivery-manifest.json"),
        key=lambda path: path.stat().st_mtime,
        reverse=True,
    )
    if not candidates:
        raise FileNotFoundError(f"未找到交付清单: {delivery_dir}/*-delivery-manifest.json")
    return candidates[0]


def _load_manifest(path: Path) -> dict[str, Any]:
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except Exception as exc:  # pragma: no cover - defensive branch
        raise ValueError(f"清单解析失败: {path} ({exc})") from exc
    if not isinstance(data, dict):
        raise ValueError(f"清单格式非法（非 JSON object）: {path}")
    return data


def _check_manifest(path: Path) -> tuple[bool, str]:
    data = _load_manifest(path)
    status = str(data.get("status", ""))
    missing_required = data.get("missing_required", [])
    missing_count = len(missing_required) if isinstance(missing_required, list) else -1
    included_files = data.get("included_files", [])
    included_count = len(included_files) if isinstance(included_files, list) else -1

    if status != "ready":
        return False, f"交付状态非 ready: status={status}"
    if missing_count != 0:
        return False, f"仍有缺失必需项: missing_required_count={missing_count}"
    if included_count <= 0:
        return False, "交付清单为空: included_files 为空"
    return True, "交付门禁通过"


def _write_skipped_quality_gate_note(smoke_dir: Path, project_name: str) -> Path:
    report = smoke_dir / "output" / f"{project_name}-quality-gate.md"
    report.write_text(
        "\n".join(
            [
                "# 质量门禁报告",
                "",
                "> delivery smoke 使用 `--skip-quality-gate` 仅验证交付打包链路。",
                f"> generated_at: {datetime.now(UTC).isoformat()}",
            ]
        )
        + "\n",
        encoding="utf-8",
    )
    return report


def _auto_confirm_review(cli: Any, review_type: str) -> None:
    result = cli.run(
        [
            "review",
            review_type,
            "--status",
            "confirmed",
            "--comment",
            "隔离发布冒烟夹具确认，不代表真实用户批准",
            "--actor",
            "release-smoke-fixture",
        ]
    )
    if result != 0:
        raise RuntimeError(f"pipeline smoke {review_type} 确认失败: exit={result}")


def _run_smoke(project_root: Path) -> Path:
    # 延迟导入，避免仅校验 manifest 时引入额外依赖
    from fundev.cli import FundevCLI
    from fundev.user_directories import UserDirectoryContext
    from fundev.workflow_guard import docs_gate_status, preview_gate_status
    from scripts.delivery_smoke_browser import (
        FIXTURE_MARKER,
        describe_fixture,
        install_fixture,
        run_fixture_tests,
        scope_fixture_tasks,
        verify_fixture_tasks,
        verify_in_browser,
    )

    report_dir = project_root / "output" / "release" / ("delivery-smoke-" + uuid.uuid4().hex)
    report_dir.mkdir(parents=True, exist_ok=False)
    browser_runs: list[dict[str, Any]] = []
    completed = False
    with (
        tempfile.TemporaryDirectory(prefix="fundev-delivery-smoke-") as tmp,
        tempfile.TemporaryDirectory(prefix="fundev-delivery-home-") as home,
    ):
        smoke_dir = Path(tmp)
        old_cwd = Path.cwd()
        old_environment = dict(os.environ)
        environment = UserDirectoryContext.from_home(Path(home)).environment()
        for key in list(environment):
            if any(
                part in key.upper() for part in ("API_KEY", "AUTH_TOKEN", "ACCESS_TOKEN")
            ) or key in {"GH_TOKEN", "GITHUB_TOKEN"}:
                environment.pop(key)
        environment.update(FUNDEV_DISABLE_WEB="1", FUNDEV_ALLOW_NO_HOST="1")
        try:
            os.environ.clear()
            os.environ.update(environment)
            os.chdir(smoke_dir)
            (smoke_dir / ".release-smoke-fixture").write_text(FIXTURE_MARKER, encoding="utf-8")
            policy_dir = smoke_dir / ".fundev"
            policy_dir.mkdir(parents=True, exist_ok=True)
            (policy_dir / "policy.yaml").write_text(
                (
                    "require_redteam: true\n"
                    "require_quality_gate: false\n"
                    "require_rehearsal_verify: true\n"
                    "min_quality_threshold: 70\n"
                    "allowed_cicd_platforms:\n"
                    "  - all\n"
                ),
                encoding="utf-8",
            )
            cli = FundevCLI()
            result = cli.run(
                [
                    "pipeline",
                    "构建一个用于发布交付冒烟的最小登录系统测试夹具；不代表真实业务或视觉验收",
                    "--offline",
                    "--name",
                    "release-smoke",
                    "--platform",
                    "web",
                    "--frontend",
                    "react",
                    "--backend",
                    "python",
                    "--cicd",
                    "all",
                    "--skip-quality-gate",
                    "--quality-threshold",
                    "75",
                ]
            )
            if result != 0:
                raise RuntimeError(f"pipeline smoke 执行失败: exit={result}")

            manifest = smoke_dir / "output" / "delivery" / "release-smoke-delivery-manifest.json"
            if not manifest.exists():
                resume_result = 0
                described = False
                for _ in range(8):
                    docs_status = docs_gate_status(smoke_dir)
                    preview_status = preview_gate_status(smoke_dir)
                    if docs_status.get("has_context") and not docs_status.get("confirmed"):
                        if not described:
                            describe_fixture(smoke_dir, "release-smoke")
                            described = True
                        _auto_confirm_review(cli, "docs")
                    elif preview_status.get("has_context") and not preview_status.get("confirmed"):
                        install_fixture(smoke_dir, "release-smoke")
                        scope_fixture_tasks(smoke_dir, "release-smoke")
                        browser_runs.append(verify_in_browser(smoke_dir, "release-smoke"))
                        run_fixture_tests(smoke_dir, "frontend")
                        _auto_confirm_review(cli, "preview")
                    resume_result = cli.run(["run", "--resume"])
                    if manifest.exists():
                        break
                    try:
                        manifest = _latest_manifest(smoke_dir)
                        break
                    except FileNotFoundError:
                        continue
                if resume_result != 0 and not manifest.exists():
                    raise RuntimeError(f"pipeline smoke 恢复执行失败: exit={resume_result}")

            if not manifest.exists():
                # 回退查找最新 manifest，避免名称变更导致误判
                manifest = _latest_manifest(smoke_dir)

            from fundev.creators.task_executor import SpecTaskExecutor
            from fundev.deployers.delivery import DeliveryPackager

            # Updating task progress changes the candidate. Bind the reports only
            # after the original browser inputs have passed the preview gate.
            run_fixture_tests(smoke_dir, "backend")
            verify_fixture_tasks(smoke_dir, "release-smoke", "frontend")
            verify_fixture_tasks(smoke_dir, "release-smoke", "backend")
            tasks = SpecTaskExecutor(smoke_dir, "release-smoke").execute(
                "release-smoke", {"frontend": "react", "backend": "python"}, max_retries=0
            )
            if tasks.failed_tasks:
                raise RuntimeError(f"冒烟任务验收未通过 {tasks.failed_tasks}")
            packager = DeliveryPackager(smoke_dir, "release-smoke")
            manifest = Path(packager.package(cicd_platform="all")["manifest_file"])
            data = _load_manifest(manifest)
            missing_required = data.get("missing_required", [])
            if (
                isinstance(missing_required, list)
                and data.get("status") != "ready"
                and {
                    str(item.get("path", "")) for item in missing_required if isinstance(item, dict)
                }
                == {"output/release-smoke-quality-gate.md"}
            ):
                _write_skipped_quality_gate_note(smoke_dir, "release-smoke")
                manifest_payload = packager.package(cicd_platform="all")
                manifest = Path(str(manifest_payload["manifest_file"]))

            ok, message = _check_manifest(manifest)
            if not ok:
                raise RuntimeError(f"pipeline smoke 交付门禁失败: {message}")

            if not browser_runs or any(run["status"] != "PASS" for run in browser_runs):
                raise RuntimeError("交付冒烟没有完整的实际浏览器运行记录")
            smoke_manifest = report_dir / "delivery-smoke-manifest.json"
            smoke_manifest.write_text(manifest.read_text(encoding="utf-8"), encoding="utf-8")
            completed = True
            return smoke_manifest
        finally:
            os.chdir(old_cwd)
            os.environ.clear()
            os.environ.update(old_environment)
            # Preserve this run's actual screenshots and partial failures; never
            # overwrite an older report or put test confirmations in the real project.
            shutil.copytree(
                smoke_dir,
                report_dir / "fixture",
                ignore=shutil.ignore_patterns("isolated-home", "__pycache__"),
            )
            (report_dir / "smoke-result.json").write_text(
                json.dumps(
                    {
                        "status": "PASS" if completed else "FAIL",
                        "scope": "disposable delivery fixture; not product visual or host-model acceptance",
                        "browser_runs": browser_runs,
                    },
                    ensure_ascii=False,
                    indent=2,
                ),
                encoding="utf-8",
            )
            print(f"交付冒烟证据：{report_dir}")


def main() -> int:
    # These reports use UTF-8 even when stdout is a legacy Windows pipe.
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description="Fundev 交付包门禁检查")
    parser.add_argument(
        "--project-dir",
        default=".",
        help="项目根目录（默认当前目录）",
    )
    parser.add_argument(
        "--manifest",
        default="",
        help="指定 manifest 路径；不传则自动查找 output/delivery 最新文件",
    )
    parser.add_argument(
        "--smoke",
        action="store_true",
        help="执行离线 pipeline smoke，并校验交付包 ready",
    )
    args = parser.parse_args()

    project_dir = Path(args.project_dir).resolve()

    if args.smoke:
        smoke_manifest = _run_smoke(project_dir)
        print(f"[PASS] 交付门禁 smoke 通过: {smoke_manifest}")
        return 0

    try:
        manifest_path = (
            Path(args.manifest).resolve() if args.manifest else _latest_manifest(project_dir)
        )
        ok, message = _check_manifest(manifest_path)
    except Exception as exc:
        print(f"[FAIL] 交付门禁检查失败: {exc}")
        return 1

    if not ok:
        print(f"[FAIL] {message} ({manifest_path})")
        return 1

    print(f"[PASS] {message}: {manifest_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
