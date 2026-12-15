"""Project hooks use actual WorkBuddy and ZCode event shapes, without user installs."""

import json
import subprocess
import sys
from pathlib import Path

import pytest

from fundev.catalogs import PRIMARY_HOST_TOOL_IDS, PUBLIC_HOST_TOOL_IDS
from fundev.enforcement.hook_runner import run_hook_event
from fundev.enforcement.host_hooks import HostHooksConfigurator
from fundev.integrations.manager import IntegrationManager
from fundev.utils.shell import resolve_bash
from fundev.work_item_identity import start_standard_work_item


@pytest.mark.parametrize(
    "host,filename", [("workbuddy", "settings.local.json"), ("zcode", "config.json")]
)
def test_project_hooks_preserve_settings_and_round_trip(tmp_path, host, filename):
    project = tmp_path / "项目 空格"
    cfg = HostHooksConfigurator(project)
    manager = IntegrationManager(project)
    settings = project / f".{host}" / filename
    settings.parent.mkdir(parents=True)
    custom = {"matcher": "Bash", "hooks": [{"type": "command", "command": "echo original"}]}
    events = {"PreToolUse": [custom]}
    original = {
        "hooks": (
            {"enabled": True, "events": events, "timeoutMs": 6000} if host == "zcode" else events
        )
    }
    settings.write_text(json.dumps(original))
    assert not cfg.get_status(host)["hooks_installed"]
    assert settings in manager.setup(host)
    for name in ("fundev", "fundev-jam"):
        assert (
            (project / f".{host}/skills/{name}/SKILL.md")
            .read_text(encoding="utf8")
            .startswith(f"---\nname: {name}\n")
        )
        assert not (Path.home() / f".{host}/skills/{name}").exists()
    assert not (project / ".codebuddy").exists()
    assert not (project / ".claude").exists()
    before = settings.read_bytes()
    manager.setup(host)
    assert settings.read_bytes() == before
    status = cfg.get_status(host)
    assert status["hooks_installed"] and status["runtime_status"] == "unverified"
    hooks = json.loads(before)["hooks"]
    pre = hooks.get("events", hooks)["PreToolUse"]
    assert pre[0] == custom and len(pre) == 2
    command = pre[1]["hooks"][0]
    if host == "zcode":
        assert hooks["enabled"] and pre[1]["matcher"] == "*"
        assert command["type"] == "process" and command["onError"] == "deny"
        assert str(project) in command["args"]
    else:
        assert pre[1]["matcher"] == ".*"
        assert command["type"] == "command" and "commandWindows" not in command
    manager.remove(host)
    assert json.loads(settings.read_bytes()) == original
    assert not (project / f".{host}/skills/fundev/SKILL.md").exists()
    assert not (project / f".{host}/skills/fundev-jam/SKILL.md").exists()


def test_zcode_and_workbuddy_are_wizard_candidates():
    assert "zcode" in PUBLIC_HOST_TOOL_IDS and "zcode" in PRIMARY_HOST_TOOL_IDS
    assert "workbuddy" in PRIMARY_HOST_TOOL_IDS


@pytest.mark.parametrize("host", ["workbuddy", "zcode"])
def test_generated_guard_refuses_an_early_write(tmp_path, host):
    import shlex

    start_standard_work_item(tmp_path, "demo")
    cfg = HostHooksConfigurator(tmp_path)
    cfg.install_hooks(host)
    handler = cfg.generate_hooks_config(host)["PreToolUse"][0]["hooks"][0]
    if host == "zcode":
        cmd = [handler["command"], *handler["args"]]
    else:
        cmd = [resolve_bash(), "--noprofile", "--norc", "-c", handler["command"]]
        assert shlex.split(handler["command"])[-1] == host
    for path, code in [("backend/test.py", 2), ("output/demo-research.md", 0)]:
        payload = {
            "cwd": str(tmp_path),
            "tool_name": "Write",
            "tool_input": {"file_path": path},
            "agent_type": "cli" if host == "workbuddy" else "main",
        }
        r = subprocess.run(
            cmd, cwd=tmp_path, text=True, input=json.dumps(payload), capture_output=True
        )
        assert r.returncode == code, r.stderr
    assert not (tmp_path / "backend/test.py").exists()


def test_zcode_patch_all_targets_and_agent_identity(tmp_path):
    start_standard_work_item(tmp_path, "demo")

    def decision(patch, **other):
        return run_hook_event(
            tmp_path,
            event="pre-tool",
            host="zcode",
            payload={
                "toolName": "ApplyPatch",
                "toolInput": {"patch_text": patch},
                "agentName": "main",
                "cwd": str(tmp_path),
                **other,
            },
        )["exit_code"]

    head = "*** Begin Patch\n*** Add File: output/demo-research.md\n+fixture\n"
    assert decision(head + "*** End Patch") == 0
    assert decision(head + "*** Delete File: server.py\n*** End Patch") == 2
    assert decision(head + "*** End Patch", agent_id="child") == 2
    assert decision(head + "*** End Patch", mode="plan") == 2
    assert decision(head + "*** End Patch", tool_name="Read") == 2


@pytest.mark.parametrize("hooks", [{"enabled": False}, {"events": {"PreToolUse": [{"hooks": []}]}}])
def test_zcode_never_activates_disabled_foreign_hooks(tmp_path, hooks):
    path = tmp_path / ".zcode/config.json"
    path.parent.mkdir()
    before = json.dumps({"hooks": hooks}).encode()
    path.write_bytes(before)
    with pytest.raises(ValueError):
        HostHooksConfigurator(tmp_path).install_hooks("zcode")
    assert path.read_bytes() == before


@pytest.mark.parametrize("host", ["workbuddy", "zcode"])
def test_project_uninstall_keeps_personal_skill(tmp_path, host, monkeypatch):
    from fundev.cli import FundevCLI
    from fundev.integrations.install_manifest import load_install_manifest

    custom = Path.home() / f".{host}/skills/fundev/SKILL.md"
    custom.parent.mkdir(parents=True)
    custom.write_text("not owned by this project", encoding="utf-8")
    project = tmp_path / "project"
    project.mkdir()
    monkeypatch.chdir(project)
    assert FundevCLI().run(["install", "--host", host, "--yes"]) == 0
    assert load_install_manifest(project)["targets"][host]["scopes"]["global"] is False
    assert FundevCLI().run(["uninstall", "--host", host, "--yes"]) == 0
    assert custom.read_text(encoding="utf-8") == "not owned by this project"
    assert host not in load_install_manifest(project)["targets"]
    assert not (project / f".{host}/skills/fundev/SKILL.md").exists()


@pytest.mark.parametrize("host", ["workbuddy", "zcode"])
def test_owned_user_opt_in_survives_project_only_repair(tmp_path, host):
    from fundev.skills import SkillManager

    project = tmp_path / "project"
    project.mkdir()
    manager = IntegrationManager(project)
    skills = SkillManager(project)
    manager.setup(host)
    skills.install(source="fundev", target=host)
    manager.setup(host, force=True)
    manager.remove(host)
    assert set(skills.scoped_user_skill_cleanup_names(host)) == {"fundev", "fundev-jam"}
    for name in ("fundev", "fundev-jam"):
        skills.uninstall(name, host)
    assert not skills.scoped_user_skill_cleanup_names(host)


def test_zcode_existing_alternate_config_and_process_args(tmp_path):
    settings = tmp_path / "zcode.json"
    other = {"type": "process", "command": sys.executable, "args": ["different.py"]}
    original = {
        "hooks": {"enabled": True, "events": {"PreToolUse": [{"matcher": "*", "hooks": [other]}]}}
    }
    settings.write_text(json.dumps(original))
    cfg = HostHooksConfigurator(tmp_path)
    assert cfg.install_hooks("zcode") == settings
    pre = json.loads(settings.read_bytes())["hooks"]["events"]["PreToolUse"][0]
    assert pre["hooks"][0] == other and len(pre["hooks"]) == 2
    assert not (tmp_path / ".zcode/config.json").exists()
    cfg.remove_hooks("zcode")
    assert json.loads(settings.read_bytes()) == original


def test_workbuddy_rejects_foreign_child_and_respects_user_changes(tmp_path):
    manager = IntegrationManager(tmp_path)
    manager.setup("workbuddy")
    start_standard_work_item(tmp_path, "demo")
    result = run_hook_event(
        tmp_path,
        event="pre-tool",
        host="workbuddy",
        payload={
            "tool_name": "Write",
            "tool_input": {"file_path": "output/demo-research.md"},
            "agent_type": "cli",
            "agent_id": "other",
            "cwd": str(tmp_path),
        },
    )
    assert result["exit_code"] == 2
    path = tmp_path / ".workbuddy/skills/fundev/SKILL.md"
    path.write_text("my edits")
    with pytest.raises(ValueError):
        manager.setup("workbuddy", force=True)
    assert path.read_text() == "my edits"


def test_bad_zcode_settings_stop_setup_before_writes(tmp_path):
    settings = tmp_path / ".zcode/config.json"
    settings.parent.mkdir()
    settings.write_text("{")
    with pytest.raises(ValueError):
        IntegrationManager(tmp_path).setup("zcode")
    assert settings.read_text() == "{"
    assert not (tmp_path / ".zcode/skills").exists()
