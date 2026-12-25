"""Test the CLI and repair entry points with a project inside an isolated home."""

import json
from pathlib import Path

import pytest

from fundev.cli import FundevCLI
from fundev.integrations import IntegrationManager
from fundev.integrations.install_manifest import load_install_manifest
from fundev.integrations.managed_content import write_owned_file
from fundev.migrate import migrate_project


@pytest.fixture
def project(monkeypatch):
    folder = Path.home() / "work" / "example"
    folder.mkdir(parents=True)
    monkeypatch.chdir(folder)
    return folder


def test_default_wizard_installs_both_skills_for_this_project_only(project, monkeypatch):
    cli = FundevCLI()
    monkeypatch.setattr(cli, "_interactive_host_selector", lambda **_: ["codex"])
    monkeypatch.setattr(cli, "_detect_host_targets", lambda **_: ([], {}))
    for _ in range(2):
        assert cli.run([]) == 0
        for name in ("fundev", "fundev-jam"):
            assert (project / ".agents/skills" / name / "SKILL.md").is_file()
        assert not (Path.home() / ".agents").exists()
        assert not (Path.home() / ".codex").exists()
        entry = load_install_manifest(project)["targets"]["codex"]
        assert entry["scopes"]["project"] and not entry["scopes"]["global"]
        assert entry["paths"] and all(Path(p).is_relative_to(project) for p in entry["paths"])
        report = next((project / "output/maintenance").glob("host-onboard-smoke-*.json"))
        assert json.loads(report.read_text(encoding="utf-8"))["install_scope"] == "project-only"


def test_bulk_onboarding_never_adds_user_integrations(project, monkeypatch):
    # An online release check used to leave a version cache outside the project.
    monkeypatch.delenv("FUNDEV_DISABLE_WEB", raising=False)
    monkeypatch.setattr("fundev.version_check._fetch_latest", lambda: "4.1.0")
    cli = FundevCLI()
    assert cli.run(["onboard", "--yes", "--force"]) == 0
    targets = load_install_manifest(project)["targets"]
    available = cli._public_host_targets(integration_manager=IntegrationManager(project))
    assert set(targets) == set(available)
    for entry in targets.values():
        assert not entry["scopes"]["global"]
        assert all(Path(path).is_relative_to(project) for path in entry["paths"])
    assert all(p.is_relative_to(project) for p in Path.home().rglob("*") if p.is_file())


def test_home_is_not_a_project(monkeypatch):
    monkeypatch.chdir(Path.home())
    assert FundevCLI().run(["install", "--host", "codex", "--yes"]) != 0
    assert not (Path.home() / ".agents").exists()
    assert not (Path.home() / "AGENTS.md").exists()


@pytest.mark.parametrize("target", ["codex", "claude-code", "opencode", "kimi-code", "trae"])
def test_project_preview_excludes_user_paths(project, target):
    manager = IntegrationManager(project)
    paths = manager.collect_managed_surface_paths(target, include_user_surfaces=False)
    assert paths and all(p.is_relative_to(project) for p in paths.values())
    assert all(k.startswith(("project:", "project-slash:")) for k in paths)
    assert any(
        not p.is_relative_to(project)
        for p in manager.collect_managed_surface_paths(target, include_user_surfaces=True).values()
    )


def test_stale_project_repair_and_migration_leave_existing_user_files_alone(project):
    cli = FundevCLI()
    args = ["onboard", "--host", "opencode", "--yes"]
    user = Path.home() / ".config/opencode"
    skill = user / "skills/fundev/SKILL.md"
    skill.parent.mkdir(parents=True)
    skill.write_bytes(b"personal copy")
    assert cli.run([*args, "--force"]) == 0
    command = project / ".opencode/commands/fundev.md"
    write_owned_file(project, command, b"stale")
    assert cli.run(args) == 0
    assert "FUNDEV_FLOW_CONTRACT_V1" in command.read_text(encoding="utf-8")
    migrate_project(project)
    assert skill.read_bytes() == b"personal copy"
    assert [p for p in user.rglob("*") if p.is_file()] == [skill]
    entry = load_install_manifest(project)["targets"]["opencode"]
    assert entry["scopes"]["project"] and not entry["scopes"]["global"]


def test_explicit_user_scope_is_additive(project, monkeypatch):
    cli = FundevCLI()
    monkeypatch.setattr(cli, "_detect_host_targets", lambda **_: ([], {}))
    args = ["install", "--host", "codex", "--yes", "--with-user-surfaces"]
    assert cli.run(args) == 0
    for root in (project, Path.home()):
        for name in ("fundev", "fundev-jam"):
            assert (root / ".agents/skills" / name / "SKILL.md").is_file()
    assert (Path.home() / ".codex/AGENTS.md").is_file()
    assert load_install_manifest(project)["targets"]["codex"]["scopes"]["global"]


def test_trae_cn_project_skills_are_invocable_templates(project):
    IntegrationManager(project).setup("trae-cn")
    for name in ("fundev", "fundev-jam"):
        path = project / ".trae/skills" / name / "SKILL.md"
        assert path.read_text(encoding="utf-8").startswith(f"---\nname: {name}\n")


def test_web_repair_restores_only_project_skill_and_commands(project):
    from fundev.web.api_host_support import run_host_doctor

    IntegrationManager(project).setup("claude-code")
    skill = project / ".claude/skills/fundev/SKILL.md"
    skill.unlink()
    run_host_doctor(project, host="claude-code", repair=True)
    assert skill.is_file()
    assert not (Path.home() / ".claude").exists()
