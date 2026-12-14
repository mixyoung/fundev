"""Integration boundaries for project hooks. All Core approvals below are synthetic."""

import json
import subprocess
import sys

import pytest

from fundev.enforcement.hook_runner import run_hook_event
from fundev.enforcement.host_hooks import HostHooksConfigurator
from fundev.integrations.manager import IntegrationManager
from fundev.work_item_identity import bind_standard_work_item, start_standard_work_item
from fundev.workflow_guard import save_bound_docs_confirmation


def invoke(root, name, **args):
    payload = {"cwd": str(root), "tool_name": name, "tool_input": args, "session_id": "local"}
    return run_hook_event(root, event="pre-tool", payload=payload)["exit_code"]


def write(root, path):
    return invoke(root, "Write", file_path=str(root / path), content="x")


def patch(root, *headers):
    body = "\n".join("*** " + header for header in headers)
    return invoke(root, "apply_patch", command=f"*** Begin Patch\n{body}\n*** End Patch")


def start(root, *, frontend="none"):
    (root / "fundev.yaml").write_text(
        f"name: fixture\nplatform: {'cli' if frontend == 'none' else 'web'}\n"
        f"frontend: {frontend}\nbackend: python\n",
        encoding="utf-8",
    )
    start_standard_work_item(root, "demo")


def documents(root):
    (root / "output").mkdir(exist_ok=True)
    for part in ("research", "prd", "uiux", "architecture"):
        (root / f"output/demo-{part}.md").write_text(f"# {part}\n", encoding="utf-8")


def confirm(root):
    save_bound_docs_confirmation(root, {"status": "confirmed", "actor": "test"})
    change = root / ".fundev/changes/demo"
    change.mkdir(parents=True)
    for file in ("proposal.md", "tasks.md"):
        (change / file).write_text("# fixture\n", encoding="utf-8")
    bind_standard_work_item(root, "demo")


def test_inactive_project_and_unrelated_commands(tmp_path):
    assert write(tmp_path, "app.py") == 0
    assert invoke(tmp_path, "Bash", command="git commit -m example") == 0
    assert not (tmp_path / ".fundev").exists()


def test_prompt_and_patch_never_approve_or_advance(tmp_path):
    start(tmp_path)
    state = tmp_path / ".fundev/workflow-state.json"
    before = state.read_bytes()
    assert patch(tmp_path, "Add File: output/demo-research.md\n+research") == 0
    assert write(tmp_path, "backend/example.py") == 2
    assert write(tmp_path, "output/old-research.md") == 2
    assert patch(tmp_path, "Add File: output/demo-research.md\n+ok", "Delete File: app.py") == 2
    assert patch(tmp_path, "Update File: output/demo-research.md", "Move to: app.py") == 2
    assert invoke(tmp_path, "apply_patch", command="unrecognized") == 2
    assert invoke(tmp_path, "Bash", command="git status --short") == 0
    assert invoke(tmp_path, "Bash", command="git commit -m go") == 2
    assert invoke(tmp_path, "Bash", command="git status && echo yes > app.py") == 2
    assert invoke(tmp_path, "mcp__files__write_file", path="app.py") == 2
    assert state.read_bytes() == before


def test_docs_spec_and_non_ui_implementation(tmp_path):
    start(tmp_path)
    (tmp_path / "output").mkdir()
    (tmp_path / "output/demo-research.md").write_text("# research")
    assert write(tmp_path, "output/demo-prd.md") == 0
    assert write(tmp_path, "output/demo-research.md") == 2
    documents(tmp_path)
    assert write(tmp_path, "output/demo-prd.md") == 2
    assert write(tmp_path, ".fundev/changes/demo/proposal.md") == 2
    assert invoke(tmp_path, "Bash", command="fundev review docs --status confirmed") == 2
    save_bound_docs_confirmation(tmp_path, {"status": "confirmed", "actor": "test"})
    assert write(tmp_path, "backend/service.py") == 2
    assert (
        invoke(
            tmp_path,
            "Bash",
            command="fundev spec propose demo --title refund --description duplicate",
        )
        == 0
    )
    assert (
        invoke(
            tmp_path,
            "Bash",
            command="fundev spec propose other --title refund --description duplicate",
        )
        == 2
    )
    assert (
        invoke(
            tmp_path,
            "Bash",
            command="fundev spec propose demo --title 示例 --description 订单 --changed-surfaces backend api --work-mode evolve --governance-depth architectural",
        )
        == 0
    )
    assert (
        invoke(
            tmp_path,
            "Bash",
            command="fundev spec propose demo --title 示例 --description 订单; git push",
        )
        == 2
    )
    confirm(tmp_path)
    assert write(tmp_path, ".fundev/changes/demo/tasks.md") == 0
    assert write(tmp_path, ".fundev/changes/other/tasks.md") == 2
    assert write(tmp_path, "backend/service.py") == 0
    assert invoke(tmp_path, "Bash", command="pytest -q") == 0
    assert invoke(tmp_path, "Bash", command="git push") == 2
    for target in (
        ".fundev/workflow-state.json",
        ".claude/settings.local.json",
        ".codex/hooks.json",
        ".git/config",
        "output/demo-quality-gate.json",
        "../outside.py",
    ):
        assert write(tmp_path, target) == 2
    (tmp_path / "output/demo-prd.md").write_text("changed")
    assert write(tmp_path, "backend/service.py") == 2


def test_frontend_only_and_read_only(tmp_path):
    start(tmp_path, frontend="react")
    documents(tmp_path)
    confirm(tmp_path)
    assert write(tmp_path, "frontend/src/view.tsx") == 0
    assert write(tmp_path, "backend/api.py") == 2
    assert patch(tmp_path, "Update File: frontend/src/view.tsx", "Move to: backend/api.py") == 2
    assert invoke(tmp_path, "Bash", command="npm publish") == 2
    event = {
        "tool_name": "Edit",
        "tool_input": {"file_path": "frontend/src/view.tsx"},
        "permission_mode": "plan",
        "cwd": str(tmp_path),
    }
    assert run_hook_event(tmp_path, event="pre-tool", payload=event)["exit_code"] == 2


def test_no_fallback_on_corruption_or_foreign_binding(tmp_path):
    start(tmp_path)
    state = tmp_path / ".fundev/workflow-state.json"
    raw = json.loads(state.read_text(encoding="utf-8"))
    raw["dsh_binding"] = {"protocol": "dsh-v1", "session_id": "another"}
    state.write_text(json.dumps(raw))
    assert write(tmp_path, "output/demo-research.md") == 2
    state.write_text("{")
    assert write(tmp_path, "output/demo-research.md") == 2
    assert invoke(tmp_path, "Bash", command="git status") == 0
    assert state.read_text() == "{"


def test_codex_project_hooks_share_one_configuration(tmp_path):
    cfg = HostHooksConfigurator(tmp_path)
    path = tmp_path / ".codex/hooks.json"
    path.parent.mkdir()
    other = {"matcher": "Bash", "hooks": [{"type": "command", "command": "echo mine"}]}
    path.write_text(json.dumps({"hooks": {"PreToolUse": [other]}}))
    assert not cfg.get_status("codex-cli")["hooks_installed"]
    assert cfg.install_hooks("codex-cli") == path
    before = path.read_bytes()
    assert cfg.install_hooks("codex") == path
    assert path.read_bytes() == before
    pre = json.loads(before)["hooks"]["PreToolUse"]
    assert pre[0] == other
    assert sum("--event pre-tool" in h["command"] for row in pre for h in row["hooks"]) == 1
    assert cfg.get_status("codex")["hooks_installed"]
    assert not (path.parent / "fundev-hooks.json").exists()


@pytest.mark.parametrize("host", ["codex", "codex-cli", "claude-code"])
def test_setup_preserves_broken_config_and_does_not_report_ready(tmp_path, host):
    cfg = HostHooksConfigurator(tmp_path)
    path = tmp_path.joinpath(*cfg.HOST_HOOK_PATHS[host])
    path.parent.mkdir(parents=True)
    path.write_bytes(b"{broken")
    with pytest.raises(ValueError):
        cfg.install_hooks(host)
    assert path.read_bytes() == b"{broken"
    assert not cfg.get_status(host)["hooks_installed"]


@pytest.mark.parametrize("host", ["codex", "codex-cli", "claude-code"])
def test_regular_setup_wires_native_guard(tmp_path, host):
    installed = IntegrationManager(tmp_path).setup(host)
    cfg = HostHooksConfigurator(tmp_path)
    path = tmp_path.joinpath(*cfg.HOST_HOOK_PATHS[host])
    assert path in installed
    assert cfg.get_status(host)["hooks_installed"]
    assert "pre-tool" in path.read_text(encoding="utf-8")


def test_guard_process_blocks_bad_input_without_traceback(tmp_path):
    start(tmp_path)
    command = [
        sys.executable,
        "-m",
        "fundev.enforcement.hook_runner",
        "--event",
        "pre-tool",
        "--project-dir",
        str(tmp_path),
    ]
    result = subprocess.run(command, input="{", capture_output=True, text=True, encoding="utf-8")
    assert result.returncode == 2
    assert "Traceback" not in result.stderr and "Fundev" in result.stderr


def test_debt_limit_checks_the_whole_patch_and_failed_patch_is_not_counted(tmp_path):
    from fundev.enforcement.edit_debt import EditDebtTracker
    from fundev.policy.manager import PipelinePolicy, PipelinePolicyManager

    PipelinePolicyManager(tmp_path).save(
        PipelinePolicy(edit_check_policy="enforce", max_unverified_files=1)
    )
    assert patch(tmp_path, "Add File: a.py\n+1", "Add File: b.py\n+2") == 2
    assert patch(tmp_path, "Add File: a.py\n+1") == 0
    event = {
        "tool_name": "apply_patch",
        "tool_input": {"command": "*** Begin Patch\n*** Add File: a.py\n+1\n*** End Patch"},
    }
    tracker = EditDebtTracker(tmp_path)
    run_hook_event(
        tmp_path, event="post-edit", payload={**event, "tool_response": {"is_error": True}}
    )
    assert not tracker.load().pending_files
    run_hook_event(tmp_path, event="post-edit", payload=event)
    assert tracker.load().pending_files == ["a.py"]
    assert patch(tmp_path, "Add File: b.py\n+2") == 2
    assert patch(tmp_path, "Update File: a.py\n+2") == 0


def test_rework_does_not_unlock_other_stages(tmp_path):
    start(tmp_path)
    documents(tmp_path)
    save_bound_docs_confirmation(tmp_path, {"status": "revision_requested", "actor": "fixture"})
    assert write(tmp_path, "output/demo-uiux.md") == 0
    assert write(tmp_path, "backend/server.py") == 2
    assert write(tmp_path, "output/another-uiux.md") == 2
    (tmp_path / "output/demo-uiux.md").write_text("different")
    assert write(tmp_path, "backend/server.py") == 2


def test_hardlinks_and_foreign_workspaces_are_rejected(tmp_path):
    start(tmp_path)
    documents(tmp_path)
    confirm(tmp_path)
    alias = tmp_path / "alias.py"
    alias.hardlink_to(tmp_path / "fundev.yaml")
    assert write(tmp_path, "alias.py") == 2
    event = {"tool_name": "Write", "tool_input": {"file_path": "ok.py"}}
    assert (
        run_hook_event(tmp_path, event="pre-tool", payload={**event, "cwd": str(tmp_path.parent)})[
            "exit_code"
        ]
        == 2
    )
    assert (
        run_hook_event(tmp_path, event="pre-tool", payload={**event, "agent_id": "child"})[
            "exit_code"
        ]
        == 2
    )


def test_shared_uninstall_removes_only_owned_commands(tmp_path):
    cfg = HostHooksConfigurator(tmp_path)
    f = cfg.install_hooks("codex")
    cfg.install_hooks("codex-cli")
    data = json.loads(f.read_bytes())
    custom = {"type": "command", "command": "echo custom"}
    data["hooks"]["PreToolUse"][0]["hooks"].append(custom)
    data["description"] = "mine"
    f.write_text(json.dumps(data))
    cfg.remove_hooks("codex")
    assert cfg.get_status("codex-cli")["hooks_installed"]
    cfg.remove_hooks("codex-cli")
    assert json.loads(f.read_bytes()) == {
        "description": "mine",
        "hooks": {"PreToolUse": [{"matcher": "", "hooks": [custom]}]},
    }


def test_old_claude_config_upgrades_without_duplicates(tmp_path):
    cfg = HostHooksConfigurator(tmp_path)
    f = tmp_path / ".claude/settings.local.json"
    f.parent.mkdir()
    prior = {"permissions": {"allow": ["Read"]}, "hooks": cfg._claude_code_hooks()}
    f.write_text(json.dumps(prior))
    assert not cfg.get_status()["hooks_installed"]
    cfg.install_hooks()
    assert cfg.get_status()["hooks_installed"]
    cfg.install_hooks()
    cfg.remove_hooks("claude-code")
    assert json.loads(f.read_bytes()) == prior


def test_status_never_implies_native_runtime_trust(tmp_path):
    cfg = HostHooksConfigurator(tmp_path)
    target = cfg.install_hooks("codex-cli")
    assert cfg.get_status("codex")["runtime_status"] == "unverified"
    data = json.loads(target.read_bytes())
    data["hooks"]["PreToolUse"][0]["hooks"][0]["command"] = "echo changed"
    target.write_text(json.dumps(data))
    assert not cfg.get_status("codex")["hooks_installed"]


def test_project_guard_does_not_mutate_ordinary_projects_or_use_prompt_approval(tmp_path):
    start(tmp_path)
    event = {"tool_name": "Write", "tool_input": {"file_path": "app.py"}, "prompt": "确认"}
    result = run_hook_event(tmp_path, event="pre-tool", payload=event)
    assert result["exit_code"] == 2
    assert not (tmp_path / ".fundev/review-state/document-confirmation.json").exists()


def test_cowork_export_and_local_nested_project(tmp_path, monkeypatch, capsys):
    import io
    from zipfile import ZipFile

    from fundev.enforcement.cowork import main
    from scripts.build_cowork_plugin import build

    dest = tmp_path / "fixture.zip"
    build(dest)
    with ZipFile(dest) as bundle:
        assert "hooks/hooks.json" in bundle.namelist()
        assert "skills/fundev/SKILL.md" in bundle.namelist()
        assert "skills/fundev-jam/SKILL.md" in bundle.namelist()
        assert b"fundev.enforcement.cowork" in bundle.read("hooks/hooks.json")
    assert capsys.readouterr().err == ""
    start(tmp_path)
    nested = tmp_path / "work"
    nested.mkdir()
    event = {"tool_name": "Edit", "tool_input": {"file_path": "main.py"}, "cwd": str(nested)}
    monkeypatch.setattr(sys, "stdin", io.StringIO(json.dumps(event)))
    assert main() == 2
    assert "Fundev" in capsys.readouterr().err


@pytest.mark.parametrize("host", ["codex", "claude-code"])
def test_explicit_hook_disable_and_unowned_keys_are_preserved(tmp_path, host):
    cfg = HostHooksConfigurator(tmp_path)
    path = tmp_path.joinpath(*cfg.HOST_HOOK_PATHS[host])
    path.parent.mkdir()
    prior = b'{"disableAllHooks":true,"hooks":{}}'
    path.write_bytes(prior)
    with pytest.raises(ValueError):
        cfg.install_hooks(host)
    assert path.read_bytes() == prior


@pytest.mark.skipif(sys.platform != "win32", reason="Windows Codex hook launcher")
def test_windows_command_handles_literal_project_path(tmp_path):
    project = tmp_path / "App O'Neil $name"
    project.mkdir()
    cfg = HostHooksConfigurator(project)
    start(project)
    command = cfg.generate_hooks_config("codex")["PreToolUse"][0]["hooks"][0]["commandWindows"]
    assert command.startswith("& '") and "O''Neil $name" in command
    assert (
        cfg.generate_hooks_config("claude-code")["PreToolUse"][-1]["hooks"][0]["onFailure"]
        == "block"
    )


def test_compressed_or_stale_state_cannot_reopen_backend(tmp_path):
    start(tmp_path)
    documents(tmp_path)
    confirm(tmp_path)
    (tmp_path / "output/demo-prd.md").write_text("new revision")
    save_bound_docs_confirmation(tmp_path, {"status": "confirmed", "actor": "test"})
    assert write(tmp_path, "backend/api.py") == 2
