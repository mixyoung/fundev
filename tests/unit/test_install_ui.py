from __future__ import annotations

import os
import subprocess
import sys
import types
from io import StringIO
from pathlib import Path
from unittest.mock import patch

from rich.console import Console
from rich.text import Text

from super_dev.cli import SuperDevCLI
from super_dev.cli_host_discovery_mixin import (
    CliHostDiscoveryMixin,
    _trigger_matches_host_capability,
)
from super_dev.integrations.manager import IntegrationManager
from super_dev.utils.shell import resolve_bash

ROOT = Path(__file__).resolve().parents[2]


class _FakeLive:
    instances: list[_FakeLive] = []

    def __init__(self, renderable, **kwargs) -> None:
        self.renderable = renderable
        self.history = [renderable]
        self.kwargs = kwargs
        type(self).instances.append(self)

    def __enter__(self):
        return self

    def __exit__(self, *args) -> None:
        return None

    def update(self, renderable, refresh: bool = True) -> None:
        self.renderable = renderable
        self.history.append(renderable)


def _renderable_text(renderable, width: int = 80) -> str:
    from io import StringIO

    output = StringIO()
    Console(file=output, width=width, force_terminal=False).print(renderable)
    return output.getvalue()


def _run_selector(monkeypatch, targets, detected, keys, width: int = 80):
    cli = SuperDevCLI()
    cli.console = Console(file=StringIO(), width=width, force_terminal=False)
    monkeypatch.setattr(
        cli,
        "_detect_host_targets",
        lambda available_targets: (list(detected), {}),
    )
    monkeypatch.setattr(
        cli,
        "_read_single_key",
        lambda: keys.pop(0),
    )
    monkeypatch.setattr("sys.stdin", types.SimpleNamespace(isatty=lambda: True))
    monkeypatch.setattr("sys.stdout", types.SimpleNamespace(isatty=lambda: True))
    _FakeLive.instances.clear()
    with (
        patch("super_dev.cli_host_discovery_mixin.RICH_AVAILABLE", True),
        patch("super_dev.cli_host_discovery_mixin.Live", _FakeLive),
    ):
        try:
            result = cli._interactive_host_selector(available_targets=list(targets))
            assert result is not None
        except ValueError as exc:
            assert "已取消" in str(exc)
    assert _FakeLive.instances
    return _FakeLive.instances[0]


def test_selector_uses_pinned_order_real_triggers_and_compact_selected_summary(monkeypatch):
    live = _run_selector(
        monkeypatch,
        ["codebuddy-cli", "cursor-cli", "codex-cli", "claude-code", "codex", "deepseek-harness"],
        ["deepseek-harness", "claude-code", "codex", "codex-cli"],
        ["ESC"],
        width=120,
    )
    text = _renderable_text(live.renderable, width=120)
    assert text.index("DeepSeek Harness") < text.index("Claude Code") < text.index("Codex CLI")
    assert "$super-dev" in text
    footer = live.renderable.renderables[-1]
    assert isinstance(footer, Text)
    assert "已选 (4/6)" in footer.plain
    assert "另有 2 个" in footer.plain


def test_trigger_validation_accepts_real_codex_entries_without_losing_fallback():
    assert _trigger_matches_host_capability("/super-dev", "native")
    assert not _trigger_matches_host_capability("$super-dev", "native")
    assert _trigger_matches_host_capability("$super-dev", "skill-list")
    assert _trigger_matches_host_capability("/super-dev", "skill-list")
    assert _trigger_matches_host_capability("super-dev:", "skill-list")
    assert not _trigger_matches_host_capability("", "skill-list")
    assert _trigger_matches_host_capability("super-dev:", "text")
    assert not _trigger_matches_host_capability("$super-dev", "text")


def test_uninstall_requires_second_u_and_other_key_cancels_without_writes(monkeypatch):
    remove_calls = []
    monkeypatch.setattr(
        IntegrationManager,
        "remove",
        lambda _self, target: remove_calls.append(target) or [],
    )
    live = _run_selector(
        monkeypatch,
        ["deepseek-harness"],
        ["deepseek-harness"],
        ["U", "ESC", "ESC"],
    )
    assert remove_calls == []
    all_text = "\n".join(_renderable_text(item) for item in live.history)
    assert "再按 U 执行" in all_text
    assert "当前未删除任何文件" in all_text
    assert "已取消卸载；未执行任何删除" in all_text


def test_uninstall_failure_is_visible_and_keeps_target_selected(monkeypatch):
    remove_calls = []

    def fail_remove(_self, target):
        remove_calls.append(target)
        raise RuntimeError("injected removal failure")

    class FakeSkillManager:
        TARGET_PATHS = {}

        def __init__(self, _project_dir) -> None:
            pass

        def skill_surface_available(self, _target) -> bool:
            return False

    monkeypatch.setattr(IntegrationManager, "remove", fail_remove)
    monkeypatch.setattr("super_dev.skills.SkillManager", FakeSkillManager)
    live = _run_selector(
        monkeypatch,
        ["deepseek-harness"],
        ["deepseek-harness"],
        ["U", "U", "ESC"],
    )
    assert remove_calls == ["deepseek-harness"]
    text = _renderable_text(live.renderable)
    assert "卸载部分失败" in text
    assert "保持选中" in text
    assert "injected removal failure" in text


def test_posix_escape_is_nonblocking(monkeypatch):
    stdin = types.SimpleNamespace(
        fileno=lambda: 7,
        read=lambda _count: "\x1b",
    )
    fake_termios = types.SimpleNamespace(
        TCSADRAIN=0,
        tcgetattr=lambda _fd: ["saved"],
        tcsetattr=lambda _fd, _mode, _settings: None,
    )
    fake_tty = types.SimpleNamespace(setraw=lambda _fd: None)
    monkeypatch.setattr(sys, "stdin", stdin)
    with (
        patch.object(os, "name", "posix"),
        patch.dict(sys.modules, {"termios": fake_termios, "tty": fake_tty}),
        patch("select.select", return_value=([], [], [])) as mocked_select,
    ):
        assert CliHostDiscoveryMixin()._read_single_key() == "ESC"
    mocked_select.assert_called_once_with([7], [], [], 0.03)


def test_install_intro_is_display_only(monkeypatch):
    cli = SuperDevCLI()
    cleanup_calls = []
    monkeypatch.setattr(
        cli,
        "_collect_runtime_install_health",
        lambda: {"healthy": False},
    )
    monkeypatch.setattr(
        cli,
        "_auto_fix_runtime_install",
        lambda _health: (_ for _ in ()).throw(AssertionError("unexpected automatic repair")),
    )
    monkeypatch.setattr(
        "super_dev.skills.SkillManager.cleanup_all_legacy",
        lambda: cleanup_calls.append("cleanup") or [],
    )
    cli._render_install_intro(args=types.SimpleNamespace(auto=False, host=None, all=False))
    assert cleanup_calls == []


def _fake_host_commands(tmp_path: Path) -> tuple[Path, Path]:
    bin_dir = tmp_path / "bin"
    bin_dir.mkdir()
    log = tmp_path / "calls.log"
    super_dev = bin_dir / "super-dev"
    super_dev.write_text(
        '#!/usr/bin/env bash\nprintf \'%s\\n\' "$*" >> "$FAKE_SUPER_DEV_LOG"\n',
        encoding="utf-8",
    )
    python = bin_dir / "python3"
    python.write_text("#!/usr/bin/env bash\nexit 0\n", encoding="utf-8")
    super_dev.chmod(0o755)
    python.chmod(0o755)
    return bin_dir, log


def _run_install_script(tmp_path: Path, *args: str) -> subprocess.CompletedProcess[str]:
    bin_dir, log = _fake_host_commands(tmp_path)
    env = os.environ.copy()
    env["PATH"] = str(bin_dir) + os.pathsep + env.get("PATH", "")
    env["FAKE_SUPER_DEV_LOG"] = str(log)
    return subprocess.run(
        [resolve_bash(), str(ROOT / "install.sh"), *args],
        cwd=tmp_path,
        env=env,
        capture_output=True,
        text=True,
        encoding="utf-8",
        timeout=30,
    )


def test_install_script_rejects_missing_targets_value(tmp_path):
    result = _run_install_script(tmp_path, "--targets")
    assert result.returncode == 2
    assert "--targets 需要一个非空" in result.stdout + result.stderr


def test_install_script_requires_explicit_targets_with_no_guided(tmp_path):
    result = _run_install_script(tmp_path, "--no-guided")
    assert result.returncode == 2
    assert "--no-guided 必须与显式" in result.stdout + result.stderr


def test_install_script_noninteractive_all_includes_dsh_and_keeps_27_hosts(tmp_path):
    result = _run_install_script(tmp_path)
    assert result.returncode == 0, result.stderr
    calls = (tmp_path / "calls.log").read_text(encoding="utf-8").splitlines()
    onboard = [line for line in calls if line.startswith("onboard --host ")]
    targets = [line.split()[2] for line in onboard]
    assert len(targets) == 27
    assert len(set(targets)) == 27
    assert "deepseek-harness" in targets
    assert targets[:4] == ["deepseek-harness", "claude-code", "codex", "codex-cli"]
    assert "自动使用 all 目标" in result.stdout


def test_install_script_invalid_confirmation_reprompts(tmp_path):
    source = (ROOT / "install.sh").read_text(encoding="utf-8")
    trim = source.split("trim() {", 1)[1].split("\n}", 1)[0]
    prompt = source.split("prompt_yes_no() {", 1)[1].split("\n}", 1)[0]
    script = tmp_path / "prompt-test.sh"
    script.write_text(
        "trim() {"
        + trim
        + "\n}\n"
        + 'warning() { printf "WARNING:%s\\n" "$1"; }\n'
        + "prompt_yes_no() {"
        + prompt
        + "\n}\n"
        + 'if prompt_yes_no "Continue?" false; then printf "accepted\\n"; '
        + 'else printf "rejected\\n"; fi\n',
        encoding="utf-8",
    )
    result = subprocess.run(
        [resolve_bash(), str(script)],
        input="not-an-answer\nn\n",
        capture_output=True,
        text=True,
        encoding="utf-8",
        timeout=10,
    )
    assert result.returncode == 0, result.stderr
    assert result.stdout.count("WARNING:输入无效") == 1
    assert result.stdout.rstrip().endswith("rejected")
