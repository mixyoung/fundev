"""Regression tests for the host selection and installation boundary."""

import json
import sys
from pathlib import Path

import pytest
import yaml

from fundev import __version__, catalogs
from fundev.cli import FundevCLI
from fundev.integrations import IntegrationManager
from fundev.skills import SkillManager
from fundev.web.api_host_support import _detect_host_targets


@pytest.mark.parametrize(
    ("target", "folder"),
    [
        ("workbuddy", ".workbuddy"),
        ("zcode", ".zcode"),
        ("vscode-copilot", ".copilot"),
        ("antigravity-cli", ".gemini/config"),
        ("kimi-code", ".kimi-code"),
    ],
)
def test_user_only_has_no_project_or_hook_side_effects(tmp_path, monkeypatch, target, folder):
    project = tmp_path / "untouched"
    project.mkdir()
    monkeypatch.chdir(project)
    cli = FundevCLI()
    args = ["install", "--user-skills-only", "--host", target, "--yes"]
    assert cli.run(args) == 0
    assert cli.run(args) == 0
    assert list(project.iterdir()) == []
    root = Path.home() / folder
    for name in ("fundev", "fundev-jam"):
        skill = root / "skills" / name / "SKILL.md"
        data = yaml.safe_load(skill.read_text("utf8").split("---", 2)[1])
        assert data["name"] == name
        assert data["version"] == __version__
    assert {p.name for p in root.iterdir()} == {"skills"}
    assert (Path.home() / ".fundev/install-manifest.json").is_file()


def test_user_install_rejects_conflict_before_writing(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    custom = Path.home() / ".zcode/skills/fundev-jam/SKILL.md"
    custom.parent.mkdir(parents=True)
    custom.write_text("user", encoding="utf-8")
    args = ["install", "--user-skills-only", "--host", "zcode", "--force"]
    assert FundevCLI().run(args) != 0
    assert custom.read_text() == "user"
    assert not (Path.home() / ".zcode/skills/fundev").exists()
    assert not (tmp_path / ".fundev").exists()


def test_qoder_cn_uses_separate_profile_and_shared_project(tmp_path):
    (Path.home() / ".qoder-cn").mkdir()
    (Path.home() / ".qoder").mkdir()
    m = IntegrationManager(tmp_path)
    skills = SkillManager(tmp_path)
    skills.install_user_builtins(["qoder-cn"])
    assert (Path.home() / ".qoder-cn/skills/fundev/SKILL.md").exists()
    assert not (Path.home() / ".qoder/skills").exists()
    assert m.project_skill_path("qoder-cn") == m.project_skill_path("qoder")


def test_two_views_only_select_hosts_with_evidence(monkeypatch):
    for folder in (".qwen", ".zcode/cli", ".kimi"):
        (Path.home() / folder).mkdir(parents=True)
    monkeypatch.setattr(
        catalogs.shutil,
        "which",
        lambda name: name if name in {"agy", "grok", "codex", "claude"} else None,
    )
    monkeypatch.setattr(
        catalogs, "windows_desktop_installations", lambda: {"workbuddy": ["custom/WorkBuddy.exe"]}
    )
    monkeypatch.setattr(catalogs, "_windows_registry_path_candidates", lambda _: [])
    monkeypatch.setattr(catalogs, "_windows_package_manager_candidates", lambda _: [])
    monkeypatch.setattr(
        catalogs,
        "host_path_candidates",
        lambda key: [str(Path.home() / folder) for folder in [".qwen", ".zcode/cli", ".kimi"]],
    )
    targets = [
        "claude",
        "claude-code",
        "codex",
        "codex-cli",
        "kimi-code",
        "antigravity-cli",
        "cursor-cli",
        "workbuddy",
        "zcode",
        "qwen-code",
    ]
    cli = FundevCLI()._detect_host_targets(available_targets=targets)
    assert cli == _detect_host_targets(targets)
    assert cli[0] == ["claude-code", "codex-cli", "antigravity-cli", "cursor-cli", "workbuddy"]


def test_text_choice_matches_display_and_empty_cancels(monkeypatch):
    cli = FundevCLI()
    monkeypatch.setattr(cli, "_interactive_host_selector", lambda **kw: None)
    monkeypatch.setattr(cli, "_render_host_selection_guide", lambda **kw: None)
    choices = iter(["", "1"])
    monkeypatch.setattr("builtins.input", lambda _: next(choices))
    options = dict(
        available_targets=["zcode", "codex-cli", "antigravity"],
        host=None,
        all_targets=False,
        non_interactive=False,
    )
    assert cli._resolve_onboard_targets(**options) == []
    assert cli._resolve_onboard_targets(**options) == ["antigravity"]


def test_interactive_user_choice_uses_user_scope(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr(sys.stdin, "isatty", lambda: True)
    monkeypatch.setattr(sys.stdout, "isatty", lambda: True)
    monkeypatch.setattr("builtins.input", lambda _: "2")
    cli = FundevCLI()
    monkeypatch.setattr(
        cli,
        "_interactive_host_selector",
        lambda **kw: ["workbuddy", "zcode"] if kw["user_only"] else [],
    )
    assert cli.run([]) == 0
    for host in ["workbuddy", "zcode"]:
        assert (Path.home() / f".{host}/skills/fundev/SKILL.md").exists()
    assert not (tmp_path / ".fundev").exists()


def test_yes_without_detection_never_installs_all(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    cli = FundevCLI()
    monkeypatch.setattr(cli, "_detect_host_targets", lambda **kw: ([], {}))
    assert cli.run(["install", "--yes"]) != 0
    assert not (tmp_path / ".fundev").exists()


@pytest.mark.parametrize(
    ("first", "second", "root"),
    [
        ("codex", "antigravity-cli", ".agents"),
        ("copilot-cli", "vscode-copilot", ".github"),
    ],
)
def test_install_and_remove_preserves_shared_skills(tmp_path, monkeypatch, first, second, root):
    monkeypatch.chdir(tmp_path)
    cli = FundevCLI()
    assert cli.run(["install", "--host", first, "--yes"]) == 0
    path = tmp_path / root / "skills/fundev/SKILL.md"
    before = path.read_bytes()
    assert cli.run(["install", "--host", second, "--yes", "--force"]) == 0
    assert cli.run(["uninstall", "--host", second, "--yes"]) == 0
    assert path.read_bytes() == before


def test_portable_vscode_requires_actual_copilot_package(tmp_path):
    code = tmp_path / "VSCode" / "Code.exe"
    code.parent.mkdir()
    code.touch()
    assert catalogs._bundled_copilot(code) is None
    pkg = code.parent / "build123/resources/app/extensions/copilot/package.json"
    pkg.parent.mkdir(parents=True)
    pkg.write_text('{"publisher":"other","name":"copilot-chat"}', encoding="utf-8")
    assert catalogs._bundled_copilot(code) is None
    pkg.write_text('{"publisher":"GitHub","name":"copilot-chat"}', encoding="utf-8")
    assert catalogs._bundled_copilot(code) == pkg


@pytest.mark.parametrize("interactive", [True, False])
def test_combined_skills_leave_personal_rules_unchanged(monkeypatch, tmp_path, interactive):
    project = tmp_path / "project"
    project.mkdir()
    monkeypatch.chdir(project)
    cli = FundevCLI()
    if interactive:
        monkeypatch.setattr(sys.stdin, "isatty", lambda: True)
        monkeypatch.setattr(sys.stdout, "isatty", lambda: True)
        monkeypatch.setattr("builtins.input", lambda _: "3")
        monkeypatch.setattr(cli, "_interactive_host_selector", lambda **kw: ["opencode"])
    args = [] if interactive else ["install", "--host", "opencode", "--with-user-skills", "--yes"]
    assert cli.run(args) == 0
    report = next((project / "output/maintenance").glob("host-onboard-smoke-*.json"))
    assert json.loads(report.read_text("utf-8"))["install_scope"] == "project+user-skills"
    home = Path.home() / ".config/opencode"
    assert list(home.iterdir()) == [home / "skills"]
    for name in ("fundev", "fundev-jam"):
        assert (project / ".opencode/skills" / name / "SKILL.md").exists()
        assert (home / "skills" / name / "SKILL.md").exists()


def test_wizard_order_includes_every_host_once():
    from fundev.host_entry_decisions import public_host_display_order

    order = public_host_display_order()
    assert order[:12] == (
        "deepseek-harness",
        "claude-code",
        "codex",
        "codex-cli",
        "vscode-copilot",
        "cursor",
        "opencode",
        "antigravity",
        "trae-cn",
        "qoder-cn",
        "workbuddy",
        "zcode",
    )
    assert order[12:23] == (
        "kimi-code",
        "qwen-code",
        "codebuddy",
        "kiro",
        "antigravity-cli",
        "copilot-cli",
        "windsurf",
        "droid-cli",
        "cursor-cli",
        "trae",
        "jetbrains-ai",
    )
    assert len(order) == len(set(order)) == len(catalogs.HOST_TOOL_IDS)
    assert set(order) == set(catalogs.HOST_TOOL_IDS)
    assert set(catalogs.PRIMARY_HOST_TOOL_IDS).isdisjoint(
        {"claude", "gemini-cli", "trae-solocn", "roo-code"}
    )
