"""Guard the uv Windows launcher while uv replaces the running tool."""

from __future__ import annotations

import os
import subprocess
import sys
import uuid
from collections.abc import Iterator
from contextlib import contextmanager
from pathlib import Path

from packaging.utils import canonicalize_name

from .user_directories import ensure_plain_path


def _launcher(uv: str, python: Path) -> Path:
    """Bind the file to both the active uv bin directory and the tool receipt."""
    if sys.version_info >= (3, 11):
        import tomllib
    else:
        import tomli as tomllib

    directory = subprocess.run(
        [uv, "tool", "dir", "--bin"], check=True, capture_output=True, text=True, timeout=15
    ).stdout.strip()
    path = Path(directory) / "fundev.exe"
    if not path.is_absolute():
        raise ValueError("无法确认 uv 命令目录")
    ensure_plain_path(path)
    receipt = python.parent.parent / "uv-receipt.toml"
    ensure_plain_path(receipt)
    tool = tomllib.loads(receipt.read_text(encoding="utf-8")).get("tool", {})
    entries = tool.get("entrypoints", []) if isinstance(tool, dict) else []
    if not isinstance(entries, list) or not any(
        isinstance(item, dict)
        and canonicalize_name(str(item.get("from", "fundev"))) == "fundev"
        and item.get("name") == "fundev"
        and Path(str(item.get("install-path", ""))) == path
        for item in entries
    ):
        raise ValueError("uv 安装记录与命令入口不一致，未替换入口")
    return path


def _discard_launcher(backup: Path) -> None:
    try:
        backup.unlink(missing_ok=True)
    except PermissionError:
        # A mapped Windows executable can be renamed but not deleted until
        # its parent exits. Only cleanup is asynchronous, never installation.
        base = str(getattr(sys, "_base_executable", sys.executable))
        cleanup = (
            "import os,sys,time\n"
            "for _ in range(240):\n"
            " try: os.unlink(sys.argv[1]); break\n"
            " except FileNotFoundError: break\n"
            " except PermissionError: time.sleep(0.5)\n"
        )
        subprocess.Popen(
            [base, "-I", "-S", "-c", cleanup, str(backup)],
            stdin=subprocess.DEVNULL,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
        )


@contextmanager
def windows_uv_launcher(uv: str, python: Path, version: str) -> Iterator[None]:
    """Free uv's destination without killing the caller or losing its exit status."""
    launcher = _launcher(uv, python)
    origin = python.with_name("fundev.exe")
    ensure_plain_path(origin)
    if not launcher.is_file() or launcher.read_bytes() != origin.read_bytes():
        raise ValueError("uv 用户入口与工具环境不一致，已保留现有入口")
    backup = launcher.with_name(f".fundev-{uuid.uuid4().hex}.old")
    launcher.rename(backup)
    try:
        # Keep the command available until uv swaps it. This copy is not
        # mapped into the running process and can be removed by uv.
        with launcher.open("xb") as temporary:
            temporary.write(backup.read_bytes())
        yield
        if _launcher(uv, python) != launcher or launcher.read_bytes() != origin.read_bytes():
            raise ValueError("更新后的 uv 命令入口与工具环境不一致")
        result = subprocess.run(
            [str(launcher), "--version"],
            capture_output=True,
            timeout=60,
            check=True,
            env={**os.environ, "FUNDEV_DISABLE_WEB": "1", "PYTHONDONTWRITEBYTECODE": "1"},
            cwd=python.parent,
        )
        if result.stdout.strip() != f"fundev {version}".encode():
            raise ValueError("更新后的 fundev 命令版本与目标版本不一致")
    except BaseException:
        # Never overwrite an unrelated file created by another program.
        if not launcher.exists():
            backup.rename(launcher)
        elif launcher.is_file() and (
            launcher.read_bytes() == backup.read_bytes()
            or (origin.is_file() and launcher.read_bytes() == origin.read_bytes())
        ):
            backup.replace(launcher)
        else:
            raise RuntimeError(f"入口发生并发变化，原入口已保存在 {backup}") from None
        raise
    else:
        _discard_launcher(backup)
