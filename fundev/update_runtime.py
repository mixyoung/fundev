"""Fork update orchestration and a fresh-process, scope-limited post-install check."""

from __future__ import annotations

import argparse
import hashlib
import importlib.metadata as metadata
import json
import os
import shutil
import subprocess
import sys
import tempfile
import zipfile
from contextlib import nullcontext
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from packaging.utils import canonicalize_name
from packaging.version import Version

from . import __version__
from .integrations.managed_content import atomic_write, plain_path
from .release_channel import REPOSITORY, latest_release, verified_wheel
from .update_hosts import refresh_hosts, snapshot_hosts
from .update_windows import windows_uv_launcher


@dataclass(frozen=True)
class Installation:
    method: str
    python: Path
    installer: str

    def command(self, wheel: Path) -> list[str]:
        if self.method == "uv":
            base = str(getattr(sys, "_base_executable", self.python))
            command = [self.installer, "tool", "install", "--force", "--python", base]
            if sys.platform == "win32" and "UV_LINK_MODE" not in os.environ:
                command.append("--link-mode=copy")
            return [*command, str(wheel)]
        if self.method == "uv-pip":
            return [
                self.installer,
                "pip",
                "install",
                "--python",
                str(self.python),
                "--upgrade",
                str(wheel),
            ]
        return [str(self.python), "-m", "pip", "install", "--upgrade", str(wheel)]


def detect_installation(preferred: str) -> Installation:
    distribution = metadata.distribution("fundev")
    direct = json.loads(distribution.read_text("direct_url.json") or "{}")
    if "dir_info" in direct or not Path(__file__).resolve().is_relative_to(
        Path(sys.prefix).resolve()
    ):
        raise ValueError("源码/editable 安装：请在源码仓库审查后更新并重新安装；本命令不操作 Git")
    location = Path(str(distribution.locate_file(""))).resolve()
    if not location.is_relative_to(Path(sys.prefix).resolve()) or sys.prefix == sys.base_prefix:
        raise ValueError("不是可确认归属的隔离安装；请在原 pip/uv 环境手工安装本 fork wheel")
    urls = distribution.metadata.get_all("Project-URL") or []
    if not any(url.endswith(f"https://github.com/{REPOSITORY}") for url in urls):
        raise ValueError("当前安装来源不能确认为本 fork，未自动覆盖")
    python = Path(sys.executable).absolute()  # resolve() would lose POSIX venv symlinks
    uv = shutil.which("uv")
    receipt = Path(sys.prefix) / "uv-receipt.toml"
    if receipt.exists():
        if not uv:
            raise ValueError("这是 uv tool 安装，但未找到 uv")
        root = subprocess.run(
            [uv, "tool", "dir"], check=True, capture_output=True, text=True, timeout=15
        ).stdout.strip()
        if Path(sys.prefix).resolve() != (Path(root) / "fundev").resolve():
            raise ValueError("uv tool 目录与当前解释器不一致")
        if sys.version_info >= (3, 11):
            import tomllib
        else:
            import tomli as tomllib
        config = tomllib.loads(receipt.read_text(encoding="utf-8"))
        tool = config.get("tool")
        requirements = tool.get("requirements") if isinstance(tool, dict) else None
        if not isinstance(requirements, list):
            raise ValueError("uv tool 依赖记录无效，未自动升级")
        if len(requirements) > 1:
            raise ValueError("无法验证 uv tool 附加依赖的原始来源和制品，请在原环境手工更新")
        if (
            not requirements
            or not isinstance(requirements[0], dict)
            or canonicalize_name(str(requirements[0].get("name", ""))) != "fundev"
        ):
            raise ValueError("uv tool 的 fundev 来源约束不唯一，未自动升级")
        if requirements[0].get("extras"):
            raise ValueError("无法验证 uv tool 附加依赖的原始来源和制品，请在原环境手工更新")
        method = "uv"
    else:
        installed_by = (distribution.read_text("INSTALLER") or "").strip()
        if installed_by not in {"pip", "uv"}:
            raise ValueError("安装器归属未知，未猜测 pip 或 uv")
        method = "uv-pip" if installed_by == "uv" and uv else "pip"
    if preferred != "auto" and preferred != ("uv" if method.startswith("uv") else "pip"):
        raise ValueError(
            f"指定方式 {preferred} 与现有安装 {method} 不一致；不会切换或新建另一套安装"
        )
    return Installation(method, python, uv or "")


def _retain_uv_wheel(wheel: Path) -> Path:
    """uv records the local wheel path in its receipt, even after temp cleanup."""
    content = wheel.read_bytes()
    checksum = hashlib.sha256(content).hexdigest()
    cache = Path.home() / ".cache" / "fundev" / "releases"
    target = cache / checksum / wheel.name
    plain_path(target)
    if not target.exists():
        atomic_write(target, content, expected=None, check_current=True)
    if target.read_bytes() != content:
        raise ValueError("本地更新包与已校验文件不一致")
    return target


def _wheel_hashes(wheel: Path) -> dict[str, str]:
    with zipfile.ZipFile(wheel) as archive:
        return {
            name: hashlib.sha256(archive.read(name)).hexdigest()
            for name in archive.namelist()
            if name.startswith("fundev/") and not name.endswith("/")
        }


def post_install(
    project: Path, payload: dict[str, Any], *, expected: str, include_user: bool
) -> dict[str, Any]:
    distribution = metadata.distribution("fundev")
    if __version__ != expected or distribution.version != expected:
        raise ValueError("新进程的模块/安装版本与目标版本不一致，未刷新宿主")
    hashes = payload["files"]
    if not hashes or "fundev/__init__.py" not in hashes:
        raise ValueError("缺少制品文件校验范围")
    for relative, digest in hashes.items():
        path = Path(relative)
        if path.is_absolute() or ".." in path.parts or path.parts[0] != "fundev":
            raise ValueError("制品校验路径无效")
        installed = Path(str(distribution.locate_file(relative)))
        if hashlib.sha256(installed.read_bytes()).hexdigest() != digest:
            raise ValueError(f"新安装文件或静态资源不一致：{relative}")
    from .cli import FundevCLI

    FundevCLI()  # Import and construct from the new runtime; no workflow/doctor writes.
    report = refresh_hosts(project, payload["hosts"], include_user=include_user)
    return {"version": __version__, "files_verified": len(hashes), **report}


def _show_post_result(result: subprocess.CompletedProcess[str], console: Any) -> int:
    """Decode the child protocol before rendering text, including partial success."""
    try:
        report = json.loads(result.stdout)
        if not isinstance(report, dict):
            raise ValueError
        if report.get("error"):
            console.print("新版校验或项目刷新失败", style="bold red")
            console.print(str(report["error"]), markup=False)
            return 2
        changed, issues = report["changed"], report["issues"]
        if not isinstance(changed, list) or not isinstance(issues, list):
            raise ValueError
        verified = f"版本 {report['version']}，已校验 {report['files_verified']} 个包文件"
    except (KeyError, TypeError, ValueError):
        console.print("新版验证进程未返回有效结果，请运行 fundev --version 核对当前版本。")
        if result.stderr.strip():
            console.print(result.stderr.strip().splitlines()[-1][:300], markup=False)
        return 2

    partial = bool(result.returncode or issues)
    console.print()
    console.print(
        "更新未全部完成" if partial else "升级完成",
        style="bold yellow" if partial else "bold green",
    )
    console.print(f"命令行工具  {verified}", markup=False)
    console.print(f"宿主文件    已刷新 {len(changed)} 个，待复核 {len(issues)} 个")
    if report.get("backup_dir"):
        console.print(f"原文备份    {report['backup_dir']}", markup=False, soft_wrap=True)
    if issues:
        console.print()
        console.print("已保留原文件，请核对以下内容", style="bold yellow")
        grouped: dict[str, list[str]] = {}
        for issue in issues:
            path, _, reason = str(issue).partition(": ")
            grouped.setdefault(reason or "需要手动复核", []).append(path)
        for reason, paths in grouped.items():
            console.print(f"  {reason}（{len(paths)} 个）", markup=False)
            for path in paths:
                console.print(f"    {path}", markup=False)
        console.print()
        console.print("请先对比并保留自定义内容，确认后重新运行 fundev update。")
    elif partial:
        console.print("验证进程异常退出，请先运行 fundev --version 核对版本。")
    return 2 if partial else 0


def run_update(args: Any, console: Any) -> int:
    try:
        console.print("正在检查 Fundev 正式版本…")
        release = latest_release()
        console.print(f"当前版本：{__version__}")
        console.print(f"最新正式版：{release.version}（GitHub {REPOSITORY}）")
        if args.check:
            console.print(
                "发现新版本，可执行 fundev update。"
                if Version(release.version) > Version(__version__)
                else "当前版本已是最新或更高版本，无需升级。"
            )
            return 0
        if Version(release.version) < Version(__version__):
            console.print("当前为更高的开发版本，未安装、未迁移、未降级。")
            return 0
        installation = detect_installation(args.method)
        project = Path.cwd().resolve()
        include_user = bool(getattr(args, "include_user", False))
        hosts = snapshot_hosts(project, include_user=include_user)
        console.print(
            f"升级方式：{installation.method}；宿主刷新范围：{'项目和已存在的用户级面' if include_user else '仅当前项目'}"
        )
        with tempfile.TemporaryDirectory(prefix="fundev-update-") as temporary:
            console.print("正在下载并校验发布包…")
            wheel = verified_wheel(release, Path(temporary))
            payload = {"hosts": hosts, "files": _wheel_hashes(wheel)}
            if release.version != __version__:
                if installation.method == "uv":
                    wheel = _retain_uv_wheel(wheel)
                console.print("正在安装已校验的版本，请稍候…")
                guard = (
                    windows_uv_launcher(
                        installation.installer, installation.python, release.version
                    )
                    if sys.platform == "win32" and installation.method == "uv"
                    else nullcontext()
                )
                with guard:
                    completed = subprocess.run(
                        installation.command(wheel), check=False, timeout=600, cwd=temporary
                    )
                    if completed.returncode:
                        raise RuntimeError(
                            "安装器未成功，未刷新宿主。请先用 fundev --version 核对版本"
                        )
            console.print("正在验证安装并刷新已有宿主文件…")
            command = [
                str(installation.python),
                "-I",
                "-m",
                "fundev.update_runtime",
                "--post-install",
                "--expected",
                release.version,
                "--project",
                str(project),
            ]
            if include_user:
                command.append("--include-user")
            result = subprocess.run(
                command,
                input=json.dumps(payload),
                text=True,
                encoding="utf-8",
                capture_output=True,
                check=False,
                timeout=120,
                cwd=temporary,
            )
            return _show_post_result(result, console)
    except (
        OSError,
        ValueError,
        RuntimeError,
        zipfile.BadZipFile,
        subprocess.SubprocessError,
        metadata.PackageNotFoundError,
    ) as exc:
        console.print(f"更新受阻  {exc}", markup=False)
        console.print(f"恢复说明  https://github.com/{REPOSITORY}/releases", markup=False)
        return 1


def main() -> int:
    parser = argparse.ArgumentParser(description="Internal fresh-process update verification")
    parser.add_argument("--post-install", action="store_true", required=True)
    parser.add_argument("--expected", required=True)
    parser.add_argument("--project", type=Path, required=True)
    parser.add_argument("--include-user", action="store_true")
    args = parser.parse_args()
    try:
        report = post_install(
            args.project.resolve(),
            json.load(sys.stdin),
            expected=args.expected,
            include_user=args.include_user,
        )
        # -I ignores PYTHONIOENCODING; ASCII JSON also works on legacy Windows code pages.
        print(json.dumps(report, ensure_ascii=True))
        return 2 if report["issues"] else 0
    except Exception as exc:
        print(json.dumps({"error": str(exc)}, ensure_ascii=True))
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
