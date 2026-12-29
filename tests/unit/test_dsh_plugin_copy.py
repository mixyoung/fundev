import json
import sys
from pathlib import Path

import pytest

from fundev import __version__
from fundev.cli import FundevCLI
from fundev.integrations import dsh_plugin_copy as plugin
from fundev.user_directories import UserDirectoryContext


def test_install_copy_and_configuration_are_atomic_and_repeatable(monkeypatch):
    home = UserDirectoryContext.current().home
    expected = home / ".fundev/dsh-plugin" / __version__
    assert plugin.read_config() == {}
    assert not expected.parent.exists()
    assert plugin.install_copy() == expected
    assert (expected / "icon.png").read_bytes() == (plugin.source_dir() / "icon.png").read_bytes()
    settings = plugin.write_config()
    assert settings == home / ".fundev/dsh.json"
    assert plugin.read_config()["pythonExecutable"] == sys.executable
    timestamps = (expected.stat().st_mtime_ns, settings.stat().st_mtime_ns)
    assert plugin.install_copy() == expected
    assert plugin.write_config() == settings
    assert timestamps == (expected.stat().st_mtime_ns, settings.stat().st_mtime_ns)
    state = plugin.diagnose()
    assert state["copy_ok"] and state["config_ok"] and not state["registered"]
    assert plugin.remove() == [expected, settings]
    assert plugin.remove() == []

    def fail(*args):
        raise OSError("copy failed")

    monkeypatch.setattr(plugin.shutil, "copytree", fail)
    with pytest.raises(OSError):
        plugin.install_copy()
    assert not expected.exists() and not list(expected.parent.iterdir())


@pytest.mark.parametrize("filename", ["cordis.yml", "cordis.patch.yml", "package.json"])
def test_profile_is_read_only_and_blocks_removal(filename):
    directory = plugin.install_copy()
    config = plugin.write_config()
    context = UserDirectoryContext.current()
    profile = context.dsh_home / "profiles" / "desktop" / filename
    profile.parent.mkdir(parents=True)
    data = (
        json.dumps({"dependencies": {"fundev-dsh": "file:bundle"}})
        if filename == "package.json"
        else "- insert:\n    - id: fundev-dsh\n      name: fundev-dsh\n"
    )
    profile.write_text(data, encoding="utf-8")
    assert plugin.diagnose()["profiles"] == ["desktop"]
    with pytest.raises(ValueError, match="先在 DSH 移除"):
        plugin.remove()
    assert config.exists() and directory.is_dir()
    assert profile.read_text(encoding="utf-8") == data


def test_diagnostics_detect_drift_without_repair():
    file = plugin.install_copy() / "index.js"
    settings = plugin.write_config()
    file.write_text("changed")
    settings.write_text("{")
    result = plugin.diagnose()
    assert not result["config_ok"] and not result["copy_ok"] and result["errors"]
    with pytest.raises(ValueError):
        plugin.remove()
    assert file.read_text() == "changed" and settings.read_text() == "{"


def test_interactive_install_declines_plugin_by_default(tmp_path, monkeypatch):
    from rich.prompt import Confirm

    monkeypatch.chdir(tmp_path)
    cli = FundevCLI()
    monkeypatch.setattr(cli, "_render_install_intro", lambda **kwargs: None)
    monkeypatch.setattr(cli, "_cmd_onboard", lambda args: 0)
    monkeypatch.setattr(sys.stdin, "isatty", lambda: True)
    prompts = []

    def decline(message, *, default):
        prompts.append(default)
        return default

    monkeypatch.setattr(Confirm, "ask", decline)
    assert cli.run(["install", "--host", "deepseek-harness", "--skip-doctor"]) == 0
    assert prompts == [False]
    assert not Path(plugin.diagnose()["path"]).exists()


def test_registered_uninstall_leaves_project_intact(tmp_path, monkeypatch, capsys):
    monkeypatch.chdir(tmp_path)
    cli = FundevCLI()
    args = ["--host", "deepseek-harness"]
    assert cli.run(["install", *args, "--with-dsh-plugin", "--skip-doctor"]) == 0
    capsys.readouterr()
    profile = UserDirectoryContext.current().dsh_home / "profiles/desktop/cordis.patch.yml"
    profile.parent.mkdir(parents=True)
    profile.write_bytes((plugin.source_dir() / "cordis.patch.yml").read_bytes())
    original = {
        file: file.read_bytes()
        for file in (
            tmp_path / "AGENTS.local.md",
            tmp_path / ".dsh/skills/fundev/SKILL.md",
            tmp_path / ".dsh/skills/fundev-jam/SKILL.md",
        )
    }
    assert cli.run(["uninstall", *args, "--json"]) == 1
    report = json.loads(capsys.readouterr().out)
    assert "请先在 DSH 移除" in report["targets"][0]["errors"][0]
    assert report["targets"][0]["removed_paths"] == []
    assert all(path.read_bytes() == data for path, data in original.items())
    profile.unlink()
    assert cli.run(["uninstall", *args, "--json"]) == 0
    assert not any(file.exists() for file in original)
    assert not plugin.read_config()
    assert not Path(plugin.diagnose()["path"]).exists()


def test_doctor_checks_configured_executable_against_project_root(tmp_path):
    local = tmp_path / "python.exe"
    local.write_bytes(b"fixture")
    settings = plugin.write_config(local)
    original = settings.read_bytes()
    state = plugin.diagnose(tmp_path)
    assert not state["config_ok"] and state["errors"]
    assert settings.read_bytes() == original


def _desktop_project(tmp_path, monkeypatch):
    project = tmp_path / "work"
    project.mkdir()
    monkeypatch.chdir(project)
    desktop = UserDirectoryContext.current().dsh_home / "profiles/desktop"
    desktop.mkdir(parents=True)
    data = {"dependencies": {}, "dsh": {"profile": {"bundles": ["base"]}}}
    (desktop / "package.json").write_text(json.dumps(data))
    return desktop, data


def test_desktop_cli_uses_official_command_once_and_checks_result(tmp_path, monkeypatch):
    desktop, data = _desktop_project(tmp_path, monkeypatch)
    calls = []
    command = str(tmp_path / "bin" / "dsh")
    monkeypatch.setattr(plugin.shutil, "which", lambda name, path: command)

    def add(args, **options):
        if args == [command, "--version"]:
            assert options["cwd"] == Path(command).parent
            return plugin.subprocess.CompletedProcess(args, 0, stdout="0.4.0-rc.1\n")
        calls.append(args)
        assert options["cwd"] == UserDirectoryContext.current().home / ".fundev/dsh-plugin"
        assert not options.get("shell")
        data["dependencies"]["fundev-dsh"] = "link:bundle"
        data["dsh"]["profile"]["bundles"].append("fundev-dsh")
        (desktop / "package.json").write_text(json.dumps(data))
        target = desktop / "node_modules/fundev-dsh"
        target.mkdir(parents=True)
        (target / "package.json").write_bytes((plugin.source_dir() / "package.json").read_bytes())
        return plugin.subprocess.CompletedProcess(args, 0)

    cli = FundevCLI()
    monkeypatch.setattr(cli, "_render_install_intro", lambda **kwargs: None)
    monkeypatch.setattr(cli, "_cmd_onboard", lambda args: 0)
    monkeypatch.setattr(plugin.subprocess, "run", add)
    args = ["install", "--host", "dsh", "--yes", "--skip-doctor"]
    assert cli.run(args) == 0
    assert not calls and not plugin.read_config()
    assert cli.run([*args, "--enable-dsh-plugin"]) == 0
    assert cli.run([*args, "--enable-dsh-plugin"]) == 0
    assert calls == [[command, "plugin", "--profile", "desktop", "add", f"./{__version__}"]]
    assert plugin.read_config()["pythonExecutable"] == sys.executable
    state = plugin.diagnose()
    assert state["desktop_enabled"] and state["runtime_status"] == "unverified"
    assert state["required_dsh"] == plugin.required_dsh()


def test_unsupported_runtime_preserves_shared_configuration(tmp_path, monkeypatch):
    desktop, _ = _desktop_project(tmp_path, monkeypatch)
    original = (desktop / "package.json").read_bytes()
    command = str(tmp_path / "bin" / "dsh")
    monkeypatch.setattr(plugin.shutil, "which", lambda name, path: command)

    def probe(args, **options):
        assert args == [command, "--version"]
        return plugin.subprocess.CompletedProcess(args, 0, stdout="0.5.0\n")

    monkeypatch.setattr(plugin.subprocess, "run", probe)
    with pytest.raises(ValueError, match="DSH 0.5.0 .*不兼容"):
        plugin.prepare_plugin(Path.cwd(), desktop=True)
    assert (desktop / "package.json").read_bytes() == original
    assert not plugin.read_config()
    assert not Path(plugin.diagnose()["path"]).exists()


def test_same_version_different_engines_not_reused(tmp_path, monkeypatch):
    desktop, data = _desktop_project(tmp_path, monkeypatch)
    data["dependencies"]["fundev-dsh"] = __version__
    data["dsh"]["profile"]["bundles"].append("fundev-dsh")
    (desktop / "package.json").write_text(json.dumps(data))
    target = desktop / "node_modules/fundev-dsh"
    target.mkdir(parents=True)
    package = json.loads((plugin.source_dir() / "package.json").read_bytes())
    package["engines"]["dsh"] = ">=0.2.2 <0.3.0"
    (target / "package.json").write_text(json.dumps(package))
    report = plugin.diagnose()
    assert report["registered"] and not report["desktop_enabled"]
    assert "兼容范围不同" in report["errors"][0]
    with pytest.raises(ValueError, match="兼容范围不同"):
        plugin.prepare_plugin(Path.cwd(), desktop=True)
    assert not plugin.read_config()


@pytest.mark.parametrize("mode", ["disabled", "missing", "wrong-version", "empty-success"])
def test_desktop_no_false_success_or_silent_replacement(tmp_path, monkeypatch, mode):
    desktop, data = _desktop_project(tmp_path, monkeypatch)
    if mode != "empty-success":
        data["dependencies"]["fundev-dsh"] = "link:managed-by-user"
    if mode in ("missing", "wrong-version"):
        data["dsh"]["profile"]["bundles"].append("fundev-dsh")
    if mode == "wrong-version":
        target = desktop / "node_modules/fundev-dsh"
        target.mkdir(parents=True)
        (target / "package.json").write_text('{"name":"fundev-dsh","version":"0.1.0"}')
    profile = desktop / "package.json"
    profile.write_text(json.dumps(data))
    original = profile.read_bytes()
    calls = []

    def simulate(args, **options):
        calls.append(args)
        return plugin.subprocess.CompletedProcess(args, 0)

    monkeypatch.setattr(plugin.shutil, "which", lambda name, path: str(tmp_path / "dsh"))
    monkeypatch.setattr(plugin.subprocess, "run", simulate)
    if mode != "empty-success":
        with pytest.raises(ValueError):
            plugin.prepare_plugin(Path.cwd(), desktop=True)
        assert not plugin.read_config()
    with pytest.raises(ValueError):
        plugin.enable_desktop(plugin.install_copy(), Path.cwd())
    assert len(calls) == int(mode == "empty-success")
    assert profile.read_bytes() == original


def test_wizard_can_enable_and_refuses_unrelated_hosts(tmp_path, monkeypatch):
    from rich.prompt import Confirm

    _desktop_project(tmp_path, monkeypatch)
    monkeypatch.setattr(plugin, "_dsh_executable", lambda root: "dsh")
    monkeypatch.setattr(plugin, "_check_runtime", lambda path: None)
    cli = FundevCLI()
    calls = []
    monkeypatch.setattr(cli, "_render_install_intro", lambda **kwargs: None)
    monkeypatch.setattr(cli, "_cmd_onboard", lambda args: 0)
    monkeypatch.setattr(sys.stdin, "isatty", lambda: True)
    monkeypatch.setattr(Confirm, "ask", lambda *a, **kw: True)
    monkeypatch.setattr(plugin, "enable_desktop", lambda path, root: calls.append(path))
    assert cli.run(["install", "--host", "codex", "--enable-dsh-plugin"]) == 1
    assert not calls
    assert cli.run(["install", "--host", "dsh", "--skip-doctor"]) == 0
    assert calls == [Path(plugin.diagnose()["path"])]
