from __future__ import annotations

import os
import re
import subprocess
import sys
import types
from io import StringIO
from pathlib import Path
from unittest.mock import patch

from rich.console import Console
from rich.text import Text

from super_dev.catalogs import PRIMARY_HOST_TOOL_IDS, host_display_name
from super_dev.cli import SuperDevCLI
from super_dev.cli_host_discovery_mixin import (
    CliHostDiscoveryMixin,
    _trigger_matches_host_capability,
)
from super_dev.host_entry_decisions import (
    format_host_final_trigger,
    rank_host_targets_for_display,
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


def _run_selector(monkeypatch, targets, detected, keys, width: int = 80, height: int = 24):
    cli = SuperDevCLI()
    cli.console = Console(file=StringIO(), width=width, height=height, force_terminal=False)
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
    dsh_position = text.index("DeepSeek Harness")
    claude_position = text.index("Claude Code")
    codex_position = text.index("Codex", claude_position + len("Claude Code"))
    codex_cli_position = text.index("Codex CLI", codex_position + len("Codex"))
    assert dsh_position < claude_position < codex_position < codex_cli_position
    manager = IntegrationManager(ROOT)
    for target in ("deepseek-harness", "claude-code", "codex", "codex-cli"):
        expected = (
            manager.get_adapter_profile(target).trigger_command.replace("<需求描述>", "").strip()
        )
        assert expected in text
    footer = live.renderable.renderables[-1]
    assert isinstance(footer, Text)
    assert "已选 (4/6)" in footer.plain
    assert "另有 2 个" in footer.plain


def test_final_trigger_and_website_mirror_use_backend_profile_values():
    manager = IntegrationManager(ROOT)
    codex = manager.get_adapter_profile("codex")
    codex_cli = manager.get_adapter_profile("codex-cli")
    assert format_host_final_trigger(codex) == "App/Desktop: /super-dev | 回退: super-dev: 你的需求"
    assert format_host_final_trigger(codex_cli) == "CLI: $super-dev | 回退: super-dev: 你的需求"
    changed = types.SimpleNamespace(
        host="codex-cli",
        trigger_command="$changed-entry",
        entry_variants=codex_cli.entry_variants,
    )
    assert format_host_final_trigger(changed).startswith("CLI: $changed-entry |")

    source = (ROOT / "super-dev-website/lib/constants.ts").read_text(encoding="utf-8")
    entries = {}
    integrations = {}
    for line in source.splitlines():
        if not line.lstrip().startswith("{ name:"):
            continue
        name_match = re.search(r"name: '([^']+)'", line)
        prompt_match = re.search(r"firstPrompt: '([^']+)'", line)
        integration_match = re.search(r"integration: '([^']+)'", line)
        if name_match and prompt_match:
            entries[name_match.group(1)] = prompt_match.group(1)
        if name_match and integration_match:
            integrations[name_match.group(1)] = integration_match.group(1)
    public_targets = [
        target
        for target in PRIMARY_HOST_TOOL_IDS
        if target in {item.name for item in manager.list_targets()}
    ]
    ranked = rank_host_targets_for_display(integration_manager=manager, targets=public_targets)
    expected_names = [
        "DeepSeek Harness" if target == "deepseek-harness" else host_display_name(target)
        for target in ranked
    ]
    assert list(entries) == expected_names
    assert entries["Codex"] == codex.trigger_command
    assert entries["Codex CLI"] == codex_cli.trigger_command
    assert (
        integrations["Copilot CLI"]
        == manager.get_adapter_profile("copilot-cli").certification_level
    )
    docs = (ROOT / "super-dev-website/components/pages/DocsPageContent.tsx").read_text(
        encoding="utf-8"
    )
    assert docs.count("trigger: hostTrigger('Codex')") == 2
    assert docs.count("trigger: hostTrigger('Codex CLI')") == 2
    assert re.findall(r"\{ host: 'Copilot CLI'.*?grade: '([^']+)'", docs) == [
        "Compatible",
        "Compatible",
    ]


def test_narrow_selector_reduces_old_visible_rows_and_compacts_summary(monkeypatch):
    manager = IntegrationManager(ROOT)
    public_targets = [
        target
        for target in PRIMARY_HOST_TOOL_IDS
        if target in {item.name for item in manager.list_targets()}
    ]
    targets = rank_host_targets_for_display(integration_manager=manager, targets=public_targets)[
        :12
    ]
    detected = ["deepseek-harness", "claude-code", "codex", "codex-cli"]
    wide = _run_selector(monkeypatch, targets, detected, ["ESC"], width=120, height=24)
    narrow = _run_selector(monkeypatch, targets, detected, ["ESC"], width=80, height=24)
    wide_table = wide.renderable.renderables[1]
    narrow_table = narrow.renderable.renderables[1]
    assert len(narrow_table.columns) == len(wide_table.columns) - 1
    assert len(narrow_table.rows) == 6
    assert len(narrow_table.rows) < min(len(targets), max(5, 24 - 10))
    footer = narrow.renderable.renderables[-1]
    assert isinstance(footer, Text)
    assert "另有 2 个" in footer.plain
    assert "Codex CLI" not in footer.plain


def test_detected_experimental_hosts_remain_selected_by_default(monkeypatch):
    manager = IntegrationManager(ROOT)
    assert manager.get_adapter_profile("opencode").certification_level == "experimental"
    assert manager.get_adapter_profile("cursor").certification_level == "experimental"
    live = _run_selector(
        monkeypatch,
        ["claude-code", "opencode", "cursor"],
        ["opencode", "cursor"],
        ["ESC"],
        width=120,
    )
    text = _renderable_text(live.renderable, width=120)
    assert "[✓] OpenCode" in text
    assert "[✓] Grok Build" in text
    assert "[○] Claude Code" in text
    footer = live.renderable.renderables[-1]
    assert isinstance(footer, Text)
    assert "已选 (2/3)" in footer.plain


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


def test_uninstall_failure_is_visible_and_keeps_target_selected_for_retry(monkeypatch):
    remove_calls = []

    def fail_once(_self, target):
        remove_calls.append(target)
        if len(remove_calls) == 1:
            raise RuntimeError("injected removal failure")
        return []

    class FakeSkillManager:
        TARGET_PATHS = {}

        def __init__(self, _project_dir) -> None:
            pass

        def skill_surface_available(self, _target) -> bool:
            return False

    monkeypatch.setattr(IntegrationManager, "remove", fail_once)
    monkeypatch.setattr("super_dev.skills.SkillManager", FakeSkillManager)
    live = _run_selector(
        monkeypatch,
        ["deepseek-harness"],
        ["deepseek-harness"],
        ["U", "U", "U", "U", "ESC"],
    )
    assert remove_calls == ["deepseek-harness", "deepseek-harness"]
    failure_text = _renderable_text(live.history[2])
    assert "卸载部分失败" in failure_text
    assert "保持选中" in failure_text
    assert "injected removal failure" in failure_text
    assert "[✓] DeepSeek Harness" in failure_text
    assert "已从 1 个宿主卸载" in _renderable_text(live.renderable)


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
