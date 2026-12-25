"""End-to-end regression cases for project installation and teardown."""

import json
from pathlib import Path

import pytest

from fundev.cli import FundevCLI
from fundev.integrations.install_manifest import load_install_manifest, save_install_manifest
from fundev.integrations.managed_content import ownership
from fundev.reviewers.source_inventory import SourceInventory


@pytest.fixture
def cli(tmp_path, monkeypatch):
    project = tmp_path / "project"
    project.mkdir()
    monkeypatch.chdir(project)
    cli = FundevCLI()
    monkeypatch.setattr(cli, "_detect_host_targets", lambda **kw: (["codex"], {}))
    return cli


def install(cli, host="claude-code", *flags):
    return cli.run(["install", "--host", host, "--yes", *flags])


def uninstall(cli, host="claude-code"):
    return cli.run(["uninstall", "--host", host, "--yes"])


def entries():
    return load_install_manifest(Path.cwd())["targets"]


def custom(path):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(b"# locally maintained\n")
    return path


@pytest.mark.parametrize("flags", [[], ["--force"]])
def test_foreign_skill_cannot_force_refresh_marketplace(cli, flags):
    files = [
        custom(Path(".claude/skills/fundev/SKILL.md")),
        custom(Path(".claude-plugin/marketplace.json")),
        custom(Path(".claude/commands/fundev.md")),
    ]
    assert install(cli, "claude-code", *flags) != 0
    assert all(p.read_bytes() == b"# locally maintained\n" for p in files)
    assert not entries()


def test_project_only_cleanup_preserves_personal_files(cli, capsys):
    home = Path.home() / ".claude"
    personal = [
        custom(home / p)
        for p in (
            "skills/fundev/SKILL.md",
            "skills/fundev/notes.md",
            "commands/fundev.md",
            "agents/fundev.md",
            "CLAUDE.md",
        )
    ]
    assert install(cli) == 0
    capsys.readouterr()
    assert cli.run(["uninstall", "--host", "claude-code", "--dry-run", "--json"]) == 0
    plan = json.loads(capsys.readouterr().out)["targets"][0]
    assert not plan["planned_skill_names"]
    assert all(Path(p).is_relative_to(Path.cwd()) for p in plan["planned_surface_paths"])
    assert uninstall(cli) == 0
    assert not entries()
    assert all(p.read_bytes() == b"# locally maintained\n" for p in personal)


def test_opted_in_cleanup_only_removes_unchanged_files(cli):
    assert install(cli, "claude-code", "--with-user-surfaces") == 0
    base = Path.home() / ".claude/skills/fundev"
    note = custom(base / "notes.md")
    assert install(cli, "claude-code", "--with-user-surfaces", "--force") == 0
    assert note.is_file()
    assert install(cli) == 0
    assert entries()["claude-code"]["scopes"]["global"]
    assert uninstall(cli) == 0
    assert note.is_file() and not (base / "SKILL.md").exists()


def test_modified_project_files_survive_removal(cli):
    assert install(cli) == 0
    paths = [
        custom(Path(p)) for p in (".claude/commands/fundev.md", ".claude/skills/fundev/SKILL.md")
    ]
    assert uninstall(cli) != 0
    assert all(p.read_bytes() == b"# locally maintained\n" for p in paths)
    assert "claude-code" in entries()


@pytest.mark.parametrize(
    "first,second",
    [
        ("codex", "codex-cli"),
        ("antigravity", "gemini-cli"),
        ("opencode", "codex"),
    ],
)
def test_shared_rules_and_plugins_survive_sibling_removal(cli, first, second):
    assert install(cli, first) == 0
    expected = entries()[first]["paths"]
    assert install(cli, second) == 0
    assert install(cli, first) == 0
    assert uninstall(cli, second) == 0
    assert set(entries()) == {first}
    assert all(Path(p).is_file() for p in expected)
    assert cli.run(["doctor", "--host", first]) == 0
    if first == "opencode":
        assert "BEGIN FUNDEV CODEX" not in Path("AGENTS.md").read_text("utf-8")
    assert uninstall(cli, first) == 0
    assert not entries()


@pytest.mark.parametrize("host", ["claude-code", "opencode", "qoder", "deepseek-harness"])
def test_skipped_surfaces_are_not_written_even_by_repair(cli, host):
    assert install(cli, host, "--no-skill", "--skip-slash") == 0
    assert not list(Path.cwd().rglob("SKILL.md"))
    assert not list(Path.cwd().glob(".*/*commands*/fundev*"))
    assert not any("SKILL.md" in p for p in entries()[host]["paths"])


def test_reinstall_and_repair_record_complete_inventory(cli):
    assert install(cli) == 0
    before = entries()["claude-code"]
    assert install(cli) == 0
    assert entries()["claude-code"]["paths"] == before["paths"]
    broken = {**before, "paths": before["paths"][:1]}
    save_install_manifest(Path.cwd(), {"targets": {"claude-code": broken}})
    assert cli.run(["doctor", "--host", "claude-code", "--repair"]) == 0
    assert entries()["claude-code"]["paths"] == before["paths"]
    Path(".claude/CLAUDE.md").unlink()
    save_install_manifest(Path.cwd(), {"targets": {}})
    assert cli.run(["doctor", "--host", "claude-code", "--repair"]) == 0
    assert entries()["claude-code"]["paths"] == before["paths"]


@pytest.mark.parametrize(
    "command",
    [
        ["install", "--host", "codex", "--yes"],
        ["detect", "--host", "codex", "--no-save", "--json"],
    ],
)
def test_installation_never_writes_workflow_history(cli, command):
    Path("fundev.yaml").write_bytes(b"name: sample\n")
    original = custom(Path(".fundev/SESSION_BRIEF.md"))
    assert cli.run(command) == 0
    assert original.read_bytes() == b"# locally maintained\n"
    assert not list(Path(".fundev").glob("workflow-*"))


@pytest.mark.parametrize("action", ["reinstall", "refresh"])
def test_git_checkout_changes_only_line_endings(cli, action):
    from fundev.update_hosts import refresh_hosts, snapshot_hosts

    root = Path("CLAUDE.md")
    root.write_bytes(b"# personal")
    assert install(cli) == 0
    crlf = root.read_bytes().replace(b"\n", b"\r\n")
    root.write_bytes(crlf)
    if action == "reinstall":
        assert install(cli) == 0
    else:
        snapshot = snapshot_hosts(Path.cwd(), include_user=False)
        assert not refresh_hosts(Path.cwd(), snapshot, include_user=False)["issues"]
    assert root.read_bytes() == crlf
    record = ownership(Path.cwd())[f"{root.absolute()}|<!-- BEGIN FUNDEV CLAUDE -->"]
    assert record["prefix_hex"] == "0d0a"
    root.write_bytes(crlf.replace(b"Integration", b"Custom", 1))
    assert install(cli, "claude-code", "--force") != 0
    root.write_bytes(crlf)
    assert uninstall(cli) == 0
    assert root.read_bytes() == b"# personal"


def test_detailed_doctor_skips_source_scan_without_reports(cli, monkeypatch, capsys):
    assert install(cli) == 0
    capsys.readouterr()
    monkeypatch.setattr(SourceInventory, "_discover", lambda *a: pytest.fail("unexpected scan"))
    assert cli.run(["doctor", "--json"]) == 0
    summary = json.loads(capsys.readouterr().out)["compliance_governance_summary"]
    assert "spec=missing" in summary["source_issues"]


def test_detect_auto_is_only_detection_in_text_mode(cli):
    assert cli.run(["detect", "--auto", "--no-save"]) == 0
    assert not list(Path.cwd().iterdir())


@pytest.mark.parametrize(
    "flag,skill,command",
    [
        ("--no-skill", False, True),
        ("--skip-slash", True, False),
    ],
)
def test_individual_opt_out_keeps_the_other_surface(cli, flag, skill, command):
    assert install(cli, "claude-code", flag) == 0
    for name in ("fundev", "fundev-jam"):
        assert Path(f".claude/skills/{name}/SKILL.md").is_file() == skill
        assert Path(f".claude/commands/{name}.md").is_file() == command


def test_user_modified_opencode_command_is_not_a_stale_template(cli):
    assert install(cli, "opencode") == 0
    path = custom(Path(".opencode/commands/fundev.md"))
    assert install(cli, "opencode") != 0
    assert cli.run(["doctor", "--host", "opencode", "--repair"]) != 0
    assert path.read_bytes() == b"# locally maintained\n"


@pytest.mark.parametrize("first,second", [("codex", "codex-cli"), ("codex-cli", "codex")])
def test_shared_user_skills_remain_for_other_host(cli, first, second, capsys):
    for host in (first, second):
        assert install(cli, host, "--with-user-surfaces") == 0
    skill = Path.home() / ".agents/skills/fundev/SKILL.md"
    before = skill.read_bytes()
    capsys.readouterr()
    assert cli.run(["uninstall", "--host", second, "--dry-run", "--json"]) == 0
    plan = json.loads(capsys.readouterr().out)["targets"][0]
    assert not plan["planned_skill_names"]
    assert uninstall(cli, second) == 0
    assert skill.read_bytes() == before
    assert uninstall(cli, first) == 0
    assert not skill.exists()


def test_existing_report_is_still_validated(cli, capsys):
    assert install(cli) == 0
    capsys.readouterr()
    Path("output/spec-compliance.json").write_bytes(b'{"score": 100}')
    assert cli.run(["doctor", "--json"]) == 0
    report = json.loads(capsys.readouterr().out)["compliance_governance_summary"]
    assert report["signals"]["spec"]["artifact_status"] == "identity_missing"
    assert report["signals"]["architecture"]["score"] is None


def test_global_protocol_cannot_bypass_no_skill(cli):
    assert install(cli, "trae-cn", "--with-user-surfaces", "--no-skill") == 0
    assert not list(Path.home().rglob("SKILL.md"))
    assert not list(Path.cwd().rglob("SKILL.md"))


def test_project_only_uninstall_preserves_dsh_plugin_from_another_project(cli, monkeypatch):
    from fundev.integrations.dsh_plugin_copy import diagnose

    host = "deepseek-harness"
    assert install(cli, host, "--with-dsh-plugin") == 0
    other = Path.cwd().parent / "other"
    other.mkdir()
    with monkeypatch.context() as context:
        context.chdir(other)
        assert install(cli, host) == 0
        assert uninstall(cli, host) == 0
    assert diagnose()["copy_ok"] and diagnose()["config_ok"]
    config = Path(diagnose()["config_path"])
    before = config.read_bytes()
    config.write_bytes(b'{"local":"preserve"}')
    assert uninstall(cli, host) != 0
    assert config.read_bytes() == b'{"local":"preserve"}'
    config.write_bytes(before)
    assert uninstall(cli, host) == 0
    assert not config.exists()
