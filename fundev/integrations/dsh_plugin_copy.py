"""Prepare Fundev for either entry point. Only DSH manages the desktop profile."""

from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Any

import yaml
from packaging.version import Version

from .. import __version__
from ..user_directories import UserDirectoryContext, ensure_plain_path


def source_dir() -> Path:
    return Path(__file__).parent.resolve() / "dsh_plugin"


def required_dsh() -> str:
    manifest = json.loads((source_dir() / "package.json").read_text(encoding="utf-8"))
    return str(manifest["engines"]["dsh"])


_VERSION = r"(?:0|[1-9]\d*)(?:\.(?:0|[1-9]\d*)){2}(?:-(?:alpha|beta|rc)\.(?:0|[1-9]\d*))?"


def _compatible(version: str, requirement: str) -> bool | None:
    """Compare only our explicit bounds, including prereleases. DSH decides other forms."""
    if not re.fullmatch(_VERSION, version):
        return None
    current = Version(version)
    for clause in requirement.split("||"):
        if re.fullmatch(_VERSION, clause.strip()):
            if version == clause.strip():
                return True
            continue
        match = re.fullmatch(rf">=({_VERSION})\s+(<=?)({_VERSION})", clause.strip())
        if not match:
            return None
        lower, op, upper = match.groups()
        if current >= Version(lower) and (
            current < Version(upper) or (op == "<=" and current == Version(upper))
        ):
            return True
    return False


def _paths() -> tuple[Path, Path]:
    root = UserDirectoryContext.current().home / ".fundev"
    return root / "dsh-plugin" / __version__, root / "dsh.json"


def _contents(directory: Path) -> dict[Path, bytes]:
    ensure_plain_path(directory)
    result = {}
    for path in directory.rglob("*"):
        ensure_plain_path(path)
        if path.is_file():
            result[path.relative_to(directory)] = path.read_bytes()
    return result


def install_copy() -> Path:
    target, _ = _paths()
    ensure_plain_path(target)
    source = source_dir()
    files = _contents(source)
    manifest = json.loads(files[Path("package.json")])
    if manifest["version"] != __version__ or manifest["name"] != "fundev-dsh":
        raise ValueError("插件清单与当前 Fundev 不一致")
    if target.exists():
        if _contents(target) != files:
            raise ValueError(f"本地插件内容有变化，已保留，请核对 {target}")
        return target
    target.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=target.parent) as temp:
        staging = Path(temp) / "bundle"
        shutil.copytree(source, staging)
        staging.rename(target)
    return target


def read_config() -> dict[str, Any]:
    _, path = _paths()
    ensure_plain_path(path)
    if not path.exists():
        return {}
    data = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(data, dict):
        raise ValueError(f"配置应为 JSON 对象 {path}")
    return data


def write_config(python_executable: str | Path | None = None) -> Path:
    _, path = _paths()
    python = Path(python_executable or sys.executable)
    if not python.is_absolute() or not python.is_file():
        raise ValueError("请指定真实存在的 Python 绝对路径")
    settings = read_config()
    if settings.get("pythonExecutable") == str(python):
        return path
    settings["pythonExecutable"] = str(python)
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as stream:
        temp = Path(stream.name)
        try:
            stream.write((json.dumps(settings, indent=2, ensure_ascii=False) + "\n").encode())
        except OSError:
            stream.close()
            temp.unlink(missing_ok=True)
            raise
    try:
        os.replace(temp, path)
    finally:
        temp.unlink(missing_ok=True)
    return path


def prepare_plugin(project: Path, *, desktop: bool = False) -> tuple[Path, Path]:
    """Shared installation for CLI and first use from the desktop bundle."""
    root = project.resolve()
    python = Path(sys.executable)
    if python.is_relative_to(root) or python.resolve().is_relative_to(root):
        raise ValueError("请使用项目外的 uv 工具环境。")
    if desktop:
        # Reject conflicts before changing the shared interpreter or plugin copy.
        _desktop_enabled(_desktop_profile())
        _check_runtime(_dsh_executable(root))
    from .managed_content import digest, ownership, save_record

    bundle, config = _paths()
    key = f"dsh-plugin:{bundle}"
    prior = ownership(root).get(key, {})
    create_bundle = not bundle.exists()
    create_config = not config.exists()
    install_copy()
    write_config(python)
    # A project may reuse a plugin or settings created elsewhere without owning them.
    if create_bundle or create_config:
        save_record(
            root,
            key,
            {
                "created_bundle": create_bundle or prior.get("created_bundle", False),
                "config_sha256": (
                    digest(config.read_bytes()) if create_config else prior.get("config_sha256", "")
                ),
            },
        )
    return bundle, config


def _desktop_enabled(profile: Path) -> bool:
    data = json.loads((profile / "package.json").read_text(encoding="utf-8"))
    if not isinstance(data, dict):
        raise ValueError("无法识别 desktop 配置档。")
    name = "fundev-dsh"
    dsh = data.get("dsh")
    settings = dsh.get("profile") if isinstance(dsh, dict) else None
    bundles = settings.get("bundles") if isinstance(settings, dict) else None
    if not isinstance(bundles, list):
        raise ValueError("请先启动一次 DSH 桌面端，初始化后完全退出。")
    installed = any(
        isinstance(data.get(key), dict) and name in data[key]
        for key in ("dependencies", "devDependencies")
    )
    if not installed and name not in bundles:
        return False
    if name not in bundles:
        raise ValueError("已有停用的 fundev-dsh，请在插件页核对版本并启用。")
    manifest = profile / "node_modules" / name / "package.json"
    if not installed or not manifest.is_file():
        raise ValueError("已有登记但缺少插件文件，请在插件页修复。")
    package = json.loads(manifest.read_text(encoding="utf-8"))
    if (
        not isinstance(package, dict)
        or package.get("name") != name
        or package.get("version") != __version__
    ):
        raise ValueError(f"已有不同版本的插件，请在插件页更新到 {__version__}。")
    engines = package.get("engines")
    if not isinstance(engines, dict) or engines.get("dsh") != required_dsh():
        raise ValueError(
            f"已登记插件与当前同版插件的 DSH 兼容范围不同，请核对插件来源。预期 {required_dsh()}"
        )
    return True


def _desktop_profile() -> Path:
    home = UserDirectoryContext.current().dsh_home
    assert home is not None
    profile = home / "profiles" / "desktop"
    if not (profile / "package.json").is_file():
        raise ValueError("请先启动一次 DSH 桌面端，初始化后完全退出，再重试。")
    return profile


def _dsh_executable(root: Path) -> str:
    search = os.pathsep.join(
        item
        for item in os.get_exec_path()
        if Path(item).is_absolute() and not Path(item).resolve().is_relative_to(root)
    )
    executable = shutil.which("dsh", path=search) if search else None
    if not executable or Path(executable).resolve().is_relative_to(root):
        raise ValueError("未找到项目外的 dsh，请用 --with-dsh-plugin 准备本地目录后手动接入。")
    return executable


def _check_runtime(executable: str) -> None:
    # Only an explicit desktop install runs the host. Read-only doctor never starts it.
    try:
        probe = subprocess.run(
            [executable, "--version"],
            cwd=Path(executable).parent,
            capture_output=True,
            encoding="utf-8",
            errors="replace",
            timeout=10,
            check=False,
        )
    except subprocess.TimeoutExpired as exc:
        raise ValueError("查询 DSH 版本超时，请检查 dsh --version 后重试。") from exc
    version = probe.stdout.strip()
    required = required_dsh()
    if probe.returncode or not version:
        raise ValueError("未能读取 DSH 版本，请检查 dsh --version 后重试。")
    if _compatible(version, required) is False:
        raise ValueError(
            f"DSH {version} 与 fundev-dsh {__version__} 不兼容，插件要求 {required}。"
            "请使用兼容的 DSH 和同版 Fundev 核心、插件。"
        )


def enable_desktop(directory: Path, project: Path) -> None:
    profile = _desktop_profile()
    if _desktop_enabled(profile):
        return
    executable = _dsh_executable(project.resolve())
    # Keep shell-sensitive user paths out of the Windows dsh.cmd arguments.
    try:
        result = subprocess.run(
            [executable, "plugin", "--profile", "desktop", "add", f"./{directory.name}"],
            cwd=directory.parent,
            timeout=180,
            check=False,
        )
    except subprocess.TimeoutExpired as exc:
        raise ValueError("DSH 安装超时，请先核对桌面插件页，再决定是否重试。") from exc
    if result.returncode or not _desktop_enabled(profile):
        raise ValueError("未核对到已启用的同版插件，请检查 DSH 输出及桌面插件页。")


def _registered(value: Any) -> bool:
    if isinstance(value, list):
        return any(_registered(row) for row in value)
    if isinstance(value, dict):
        if value.get("id") == "fundev-dsh" or value.get("name") == "fundev-dsh":
            return True
        return any(_registered(child) for child in value.values())
    return False


def _profiles() -> tuple[list[str], list[str]]:
    home = UserDirectoryContext.current().dsh_home
    assert home is not None
    profiles = home / "profiles"
    matches: list[str] = []
    errors: list[str] = []
    if not profiles.is_dir():
        return matches, errors
    for profile in profiles.iterdir():
        if not profile.is_dir():
            continue
        for filename in ("cordis.yml", "cordis.patch.yml", "package.json"):
            file = profile / filename
            if not file.is_file():
                continue
            try:
                content = file.read_text(encoding="utf-8")
                if "fundev-dsh" not in content:
                    continue
                if filename == "package.json":
                    package = json.loads(content)
                    found = isinstance(package, dict) and any(
                        "fundev-dsh" in (package.get(group) or {})
                        for group in ("dependencies", "devDependencies")
                    )
                else:
                    found = _registered(yaml.safe_load(content))
                if found:
                    matches.append(profile.name)
                    break
            except (OSError, ValueError, TypeError, RecursionError, yaml.YAMLError):
                errors.append(f"无法核对 {file}")
    return sorted(matches), errors


def diagnose(project_dir: Path | None = None) -> dict[str, Any]:
    target, path = _paths()
    version = ""
    copy_ok = config_ok = False
    errors: list[str] = []
    try:
        ensure_plain_path(target / "package.json")
        if target.is_dir():
            manifest = json.loads((target / "package.json").read_text(encoding="utf-8"))
            if isinstance(manifest, dict):
                version = str(manifest.get("version", ""))
            copy_ok = version == __version__ and _contents(target) == _contents(source_dir())
    except (OSError, ValueError) as exc:
        errors.append(str(exc))
    try:
        executable = read_config().get("pythonExecutable")
        if isinstance(executable, str):
            python = Path(executable)
            config_ok = python.is_absolute() and python.is_file()
            if config_ok and project_dir is not None:
                project = project_dir.resolve()
                if python.is_relative_to(project) or python.resolve().is_relative_to(project):
                    config_ok = False
                    errors.append("请将解释器配置为项目目录之外的 Fundev Python")
    except (OSError, ValueError) as exc:
        errors.append(str(exc))
    try:
        profiles, issues = _profiles()
        errors.extend(issues)
    except OSError as exc:
        profiles = []
        errors.append(str(exc))
    desktop_enabled = False
    if "desktop" in profiles:
        try:
            desktop_enabled = _desktop_enabled(_desktop_profile())
        except (OSError, ValueError) as exc:
            errors.append(str(exc))
    return {
        "path": str(target),
        "version": version,
        "expected_version": __version__,
        "required_dsh": required_dsh(),
        "desktop_enabled": desktop_enabled,
        "runtime_status": "unverified",
        "copy_ok": copy_ok,
        "config_path": str(path),
        "config_ok": config_ok,
        "registered": bool(profiles),
        "profiles": profiles,
        "errors": errors,
    }


def project_cleanup_paths(project: Path) -> list[Path]:
    """The explicit DSH uninstall may clean only this project's opt-in installation."""
    from .managed_content import digest, ownership

    target, config = _paths()
    record = ownership(project).get(f"dsh-plugin:{target}", {})
    paths = []
    if record.get("created_bundle") is True and target.exists():
        paths.append(target)
    if record.get("config_sha256") and config.exists():
        ensure_plain_path(config)
        if digest(config.read_bytes()) != record["config_sha256"]:
            raise ValueError(f"插件配置已被修改，保留 {config}")
        paths.append(config)
    return paths


def remove(*, project: Path | None = None) -> list[Path]:
    from .managed_content import delete_record

    target, config = _paths()
    selected = project_cleanup_paths(project) if project else [target, config]
    profiles, issues = _profiles()
    if profiles:
        raise ValueError("请先在 DSH 移除 fundev-dsh 并重启，配置档 " + ", ".join(profiles))
    if issues:
        raise ValueError("。".join(issues))
    ensure_plain_path(target)
    ensure_plain_path(config)
    removed = []
    if target in selected and target.exists():
        if _contents(target) != _contents(source_dir()):
            raise ValueError(f"插件副本已被修改，保留 {target}")
        shutil.rmtree(target)
        removed.append(target)
    if config in selected and config.exists():
        config.unlink()
        removed.append(config)
    if project:
        delete_record(project, f"dsh-plugin:{target}")
    return removed
