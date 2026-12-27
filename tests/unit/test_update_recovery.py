"""Regressions for Windows self-update and interrupted 4.0.2 upgrades."""

import io
import json
import subprocess
import sys
from pathlib import Path

import pytest
from rich.console import Console

from fundev import cli_entry, update_runtime, update_windows
from fundev.integrations.install_manifest import record_install_manifest
from fundev.integrations.manager import IntegrationManager
from fundev.skills.skill_template import SkillTemplate
from fundev.update_hosts import refresh_hosts, snapshot_hosts


def register(project, host, path):
    record_install_manifest(
        project,
        host=host,
        family=IntegrationManager.host_family(host),
        scopes={"project": True, "global": False},
        paths=[str(path)],
    )


def old_skill(project):
    path = project / ".agents/skills/fundev/SKILL.md"
    path.parent.mkdir(parents=True)
    # Test the registered immutable release, even after the current template changes.
    content = subprocess.check_output(
        ["git", "show", "5086a7f746068f29d07bb225143e113c9e06d5db:.agents/skills/fundev/SKILL.md"],
        cwd=Path(__file__).resolve().parents[2],
    )
    path.write_bytes(content.replace(b"\n", b"\r\n"))
    return path


def test_interrupted_upgrade_accepts_only_registered_pristine_template(tmp_path):
    path = old_skill(tmp_path)
    original = path.read_bytes()
    assert snapshot_hosts(tmp_path, include_user=False)["issues"]
    register(tmp_path, "codex", path)
    before = snapshot_hosts(tmp_path, include_user=False)
    assert not before["issues"]
    result = refresh_hosts(tmp_path, before, include_user=False)
    assert not result["issues"] and result["changed"] == [str(path)]
    current = SkillTemplate.for_builtin("fundev", "codex").render("codex")
    assert path.read_bytes() == current.replace("\n", "\r\n").encode()
    backup = Path(result["backup_dir"]) / "0.json"
    assert json.loads(backup.read_text(encoding="utf-8"))["old"].encode() == original
    after = snapshot_hosts(tmp_path, include_user=False)
    assert not after["issues"]
    assert refresh_hosts(tmp_path, after, include_user=False)["changed"] == []


@pytest.mark.parametrize("mutation", ["edited", "receipt", "late_edit"])
def test_unverified_history_never_overwrites(tmp_path, mutation):
    path = old_skill(tmp_path)
    register(tmp_path, "codex", path)
    if mutation == "edited":
        path.write_bytes(path.read_bytes() + b"custom wording")
    before = snapshot_hosts(tmp_path, include_user=False)
    if mutation == "receipt":
        register(tmp_path, "codex", tmp_path / "different.md")
    if mutation == "late_edit":
        path.write_bytes(path.read_bytes() + b"changed during install")
    expected = path.read_bytes()
    result = refresh_hosts(tmp_path, before, include_user=False)
    assert result["issues"] and not result["changed"]
    assert path.read_bytes() == expected


@pytest.mark.parametrize("host", ["claude-code", "codex"])
def test_legacy_plugin_readme(tmp_path, host):
    manager = IntegrationManager(tmp_path)
    relative = "plugins/fundev-" + host.split("-")[0] + "/README.md"
    content = manager._append_flow_contract(
        content=manager._build_file_content(target=host, relative=relative),
        relative=relative,
    )
    path = tmp_path / relative
    path.parent.mkdir(parents=True)
    old = content.replace(" (only with `--with-user-surfaces`)", "")
    path.write_bytes(old.encode())
    register(tmp_path, host, path)
    report = refresh_hosts(
        tmp_path, snapshot_hosts(tmp_path, include_user=False), include_user=False
    )
    assert report["issues"] == [] and report["changed"] == [str(path)]
    assert path.read_bytes() == content.encode()


def test_kimi_nested_rules_are_a_whole_file(tmp_path):
    IntegrationManager(tmp_path).setup("kimi-code")
    path = tmp_path / ".kimi/AGENTS.md"
    original = path.read_bytes()
    before = snapshot_hosts(tmp_path, include_user=False)
    assert not before["issues"]
    assert any(item["path"] == str(path) for item in before["entries"])
    assert not refresh_hosts(tmp_path, before, include_user=False)["issues"]
    assert path.read_bytes() == original
    path.write_bytes(original + b"\nlocal notes")
    assert any(str(path) in line for line in snapshot_hosts(tmp_path, include_user=False)["issues"])


@pytest.mark.parametrize("host", ["gemini-cli", "qoder"])
def test_second_refresh_preserves_host_shared_paths(tmp_path, host):
    IntegrationManager(tmp_path).setup(host)
    state = tmp_path / ".fundev/install-manifest.json"
    original = {p: p.read_bytes() for p in tmp_path.rglob("*") if p.is_file() and p != state}
    for _ in range(2):
        before = snapshot_hosts(tmp_path, include_user=False)
        report = refresh_hosts(tmp_path, before, include_user=False)
        assert report["issues"] == []
        assert not report["changed"]
        assert all(path.read_bytes() == contents for path, contents in original.items())


def test_child_issues_are_readable_and_not_truncated():
    reason = "无法核实历史安装，保留原文件"
    files = [f"C:\\中文项目\\规则{i}.md: {reason}" for i in range(52)]
    data = dict(version="4.1.0", files_verified=310, changed=["one"], issues=files)
    result = subprocess.CompletedProcess([], 2, json.dumps(data, ensure_ascii=True), "")
    stream = io.StringIO()
    assert update_runtime._show_post_result(result, Console(file=stream, width=90)) == 2
    text = stream.getvalue()
    assert "更新未全部完成" in text and "待复核 52 个" in text
    assert "规则0.md" in text and "规则51.md" in text
    assert text.count(reason) == 1 and "\\u" not in text and "升级完成" not in text


@pytest.mark.parametrize("suffix", ["", ".exe"])
def test_windows_entry_does_not_keep_the_launcher_zip_open(tmp_path, monkeypatch, suffix):
    import fundev.cli

    path = str(tmp_path / "fundev.exe")
    monkeypatch.setattr(sys, "platform", "win32")
    monkeypatch.setattr(sys, "path", [path, *sys.path])
    monkeypatch.setattr(sys, "argv", [str(tmp_path / ("fundev" + suffix)), "update"])
    monkeypatch.setattr(fundev.cli, "main", lambda: 0)
    assert cli_entry.main() == 0
    assert path not in sys.path


@pytest.mark.parametrize("case", ["success", "installer_failed", "bad_version"])
def test_windows_launcher_swap_checks_version_and_restores_on_failure(tmp_path, monkeypatch, case):
    python = tmp_path / "tools/fundev/Scripts/python.exe"
    python.parent.mkdir(parents=True)
    origin = python.with_name("fundev.exe")
    launcher = tmp_path / "fundev.exe"
    for item in (launcher, origin):
        item.write_bytes(b"original")
    monkeypatch.setattr(update_windows, "_launcher", lambda *args: launcher)
    version = "0" if case == "bad_version" else "4.1.0"
    monkeypatch.setattr(
        subprocess,
        "run",
        lambda *args, **kwargs: subprocess.CompletedProcess([], 0, f"fundev {version}".encode()),
    )

    def execute():
        with update_windows.windows_uv_launcher("uv", python, "4.1.0"):
            assert launcher.read_bytes() == b"original"
            launcher.unlink()
            if case == "installer_failed":
                raise RuntimeError("installer failed")
            launcher.write_bytes(b"new")
            origin.write_bytes(b"new")

    if case == "success":
        execute()
        assert launcher.read_bytes() == b"new"
    else:
        with pytest.raises((ValueError, RuntimeError)):
            execute()
        assert launcher.read_bytes() == b"original"
    assert not list(tmp_path.glob("*.old"))
