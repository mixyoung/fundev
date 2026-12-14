"""Scope, read-only checks and user-facing output for Fundev Doctor."""

import json
import sys
from pathlib import Path

import pytest

from fundev import __version__, cli_entry
from fundev.cli import FundevCLI
from fundev.host_doctor import resolve_doctor_targets
from fundev.integrations import IntegrationManager
from fundev.integrations.install_manifest import record_install_manifest
from fundev.review_state import save_workflow_state


@pytest.fixture
def cli(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    monkeypatch.setenv("FUNDEV_DISABLE_WEB", "1")
    client = FundevCLI()
    monkeypatch.setattr(
        client, "_detect_host_targets", lambda **_: (["droid-cli", "claude-code"], {})
    )
    return client


def register(project: Path, host: str) -> None:
    record_install_manifest(
        project,
        host=host,
        family=IntegrationManager.host_family(host),
        scopes={"project": True, "global": False},
        paths=[],
    )


def test_manifest_is_independent_from_discovery_and_preserves_missing_hosts(cli, tmp_path, capsys):
    register(tmp_path, "codex")
    assert cli.run(["doctor", "--json"]) == 1
    output = capsys.readouterr()
    assert not output.err
    data = json.loads(output.out)
    assert data["target_scope"] == "manifest"
    assert data["selected_targets"] == ["codex"]
    assert data["detected_hosts"] == ["droid-cli", "claude-code"]
    assert list(data["hosts"]) == ["codex"]
    assert data["compatibility"]["total_hosts"] == 1
    assert data["primary_repair_action"]["host"] == "Codex"
    assert data["decision_card"]["selected_host"] == "codex"
    assert "dsh_plugin" not in data


@pytest.mark.parametrize("option", ["--fix", "--repair"])
def test_repair_only_writes_selected_project_files(cli, tmp_path, capsys, option):
    register(tmp_path, "codex")
    assert cli.run(["doctor", option, "--json"]) == 0
    data = json.loads(capsys.readouterr().out)
    assert data["overall_ready"] is True
    assert data["selected_targets"] == ["codex"]
    assert list(data["repair_actions"]) == ["codex"]
    assert data["primary_repair_action"]["command"] == ""
    assert (tmp_path / ".agents/skills/fundev/SKILL.md").is_file()
    assert not (tmp_path / ".factory").exists()
    assert not (tmp_path / ".claude").exists()
    assert not (Path.home() / ".agents").exists()


@pytest.mark.parametrize("args", [[], ["--auto"]])
def test_no_selection_does_not_fall_back_to_all_or_claim_a_pass(
    cli, tmp_path, monkeypatch, capsys, args
):
    if args:
        monkeypatch.setattr(cli, "_detect_host_targets", lambda **_: ([], {}))
    (tmp_path / "AGENTS.md").write_text("shared instructions", encoding="utf-8")
    before = set(tmp_path.iterdir())
    assert cli.run(["doctor", *args, "--fix", "--json"]) == 1
    data = json.loads(capsys.readouterr().out)
    assert data["hosts"] == {}
    assert not data["selected_targets"] and not data["overall_ready"]
    assert data["compatibility"]["overall_score"] is None
    assert not data.get("repair_actions")
    assert set(tmp_path.iterdir()) == before
    assert (tmp_path / "AGENTS.md").read_text(encoding="utf-8") == "shared instructions"


def test_explicit_scope_and_profile_precedence(tmp_path):
    register(tmp_path, "opencode")
    config = tmp_path / "fundev.yaml"
    config.write_text(
        "host_profile_targets: [codex, codex, dsh]\nhost_profile_enforce_selected: true\n",
        encoding="utf-8",
    )

    def resolve(host=None, auto=False, all_hosts=False):
        return resolve_doctor_targets(
            tmp_path,
            host=host,
            auto=auto,
            all_hosts=all_hosts,
            available=["codex", "claude-code", "droid-cli"],
            detected=["droid-cli"],
        )

    assert resolve() == (["codex", "deepseek-harness"], "profile")
    assert resolve(host="claude-code") == (["claude-code"], "host")
    assert resolve(auto=True) == (["droid-cli"], "auto")
    assert resolve(all_hosts=True) == (["codex", "claude-code", "droid-cli"], "all")
    config.write_text("host_profile_targets: [codex]\n", encoding="utf-8")
    assert resolve() == (["opencode"], "manifest")


def test_compact_resume_uses_one_short_prompt_and_is_read_only(cli, tmp_path, capsys):
    for host in ["codex", "claude-code"]:
        IntegrationManager(tmp_path).setup(host)
        register(tmp_path, host)
    (tmp_path / "fundev.yaml").write_text("name: demo\n", encoding="utf-8")
    save_workflow_state(
        tmp_path,
        {
            "status": "waiting_docs_confirmation",
            "current_step_label": "等待三文档确认",
            "preferred_host": "codex",
            "host_continue_prompt": "do-not-repeat-" * 150,
        },
    )
    brief = tmp_path / ".fundev/SESSION_BRIEF.md"
    brief.write_bytes(b"keep this session")
    state = tmp_path / ".fundev/workflow-state.json"
    before = state.read_bytes()
    assert cli.run(["doctor"]) == 0
    out = capsys.readouterr()
    assert "正在检查" in out.err
    assert "2/2" in out.out and "等待三文档确认" in out.out
    assert "在 Codex " in out.out and out.out.count("继续当前流程") == 1
    assert "Droid CLI" not in out.out and "do-not-repeat-" not in out.out
    assert "DSH" not in out.out and len(out.out.splitlines()) < 22
    assert cli.run(["doctor", "--json"]) == 0
    data = json.loads(capsys.readouterr().out)
    assert data["decision_card"]["selected_host"] == "codex"
    assert brief.read_bytes() == b"keep this session"
    assert state.read_bytes() == before
    assert not (tmp_path / "output").exists()


def test_compact_output_explains_selected_dsh_version_mismatch(cli, tmp_path, monkeypatch, capsys):
    for host in ("deepseek-harness", "codex"):
        IntegrationManager(tmp_path).setup(host)
        register(tmp_path, host)
    save_workflow_state(
        tmp_path,
        {
            "status": "waiting_docs_confirmation",
            "current_step_label": "等待三文档确认",
            "preferred_host": "codex",
        },
    )
    skill = tmp_path / ".dsh/skills/fundev/SKILL.md"
    original = skill.read_bytes().replace(__version__.encode(), b"0.0.1")
    skill.write_bytes(original)
    monkeypatch.setattr(cli, "_detect_host_targets", lambda **_: pytest.fail("unexpected scan"))
    assert cli.run(["doctor"]) == 1
    output = capsys.readouterr().out
    assert "1/2" in output and "0.0.1" in output and __version__ in output
    assert "fundev doctor --host deepseek-harness --repair" in output
    assert "在 Codex " in output and output.count("继续当前流程") == 1
    assert "False" not in output and "可选插件未安装" not in output
    assert skill.read_bytes() == original


def test_notice_precedes_version_lookup(cli, monkeypatch, capsys):
    monkeypatch.delenv("FUNDEV_DISABLE_WEB")

    initial = []

    def check_update():
        initial.append(capsys.readouterr().err)
        return None

    monkeypatch.setattr("fundev.version_check.check_for_update", check_update)
    assert cli.run(["doctor"]) == 1
    assert len(initial) == 1 and "正在检查" in initial[0]
    assert "尚未选择宿主" in capsys.readouterr().out


@pytest.mark.parametrize("args", [["doctor", "--json"], ["doctor", "-h"], ["--quiet", "doctor"]])
def test_silent_notices(args, monkeypatch, capsys):
    monkeypatch.setattr(sys, "argv", ["fundev", *args])
    monkeypatch.setattr("fundev.cli.main", lambda: 0)
    assert cli_entry.main() == 0
    captured = capsys.readouterr()
    assert not captured.out and not captured.err


def test_entry_responds_before_loading_cli(monkeypatch, capsys):
    monkeypatch.setattr(sys, "argv", ["fundev", "doctor"])

    def start():
        assert "正在检查" in capsys.readouterr().err
        return 0

    monkeypatch.setattr("fundev.cli.main", start)
    assert cli_entry.main() == 0


def test_web_repair_does_not_install_other_hosts(tmp_path, monkeypatch):
    from fundev.web import api_host_support

    monkeypatch.setattr(api_host_support, "_detect_host_targets", lambda _: (["droid-cli"], {}))
    register(tmp_path, "codex")
    result = api_host_support.run_host_doctor(tmp_path, repair=True)
    assert result["selected_targets"] == ["codex"]
    assert result["decision_card"]["selected_host"] == "codex"
    assert result["report"]["overall_ready"]
    assert not (tmp_path / ".factory").exists()
