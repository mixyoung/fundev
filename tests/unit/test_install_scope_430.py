"""Regression tests for the host selection and installation boundary."""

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
    m = IntegrationManager(tmp_path)
    skills = SkillManager(tmp_path)
    skills.install_user_builtins(["qoder"])
    assert (Path.home() / ".qoder-cn/skills/fundev/SKILL.md").exists()
    assert not (Path.home() / ".qoder").exists()
    assert m.resolve_global_protocol_path("qoder") == Path.home() / ".qoder-cn/AGENTS.md"
    assert m.project_skill_path("qoder") == tmp_path / ".qoder/skills/fundev/SKILL.md"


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
        available_targets=["zcode", "codex-cli"],
        host=None,
        all_targets=False,
        non_interactive=False,
    )
    assert cli._resolve_onboard_targets(**options) == []
    assert cli._resolve_onboard_targets(**options) == ["codex-cli"]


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
