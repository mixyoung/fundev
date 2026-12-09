from __future__ import annotations

import importlib.util
import shutil
import subprocess
from pathlib import Path

from scripts.check_normalization import check_generated, check_terms, check_version

ROOT = Path(__file__).resolve().parents[2]


def test_terms_rule_catches_synthetic_candidate_and_bare_statuses(tmp_path):
    docs = tmp_path / "docs"
    docs.mkdir()
    (docs / "probe.md").write_text(
        "候选版本\n"
        "PASS\n"
        "FAIL\n"
        "结果是 PASS\n"
        "通过（PASS）\n"
        "失败（FAIL）\n"
        "`PASS`\n"
        "不能用 PASS/FAIL 关键词推断\n",
        encoding="utf-8",
    )

    findings = check_terms(tmp_path)

    assert [(item.path, item.line) for item in findings] == [
        ("docs/probe.md", 1),
        ("docs/probe.md", 2),
        ("docs/probe.md", 3),
        ("docs/probe.md", 4),
    ]


def test_terms_rule_covers_docs_python_user_output_and_tsx_copy(tmp_path):
    docs = tmp_path / "docs"
    docs.mkdir()
    (docs / "probe.md").write_text("候选版本\n", encoding="utf-8")
    package = tmp_path / "fundev"
    package.mkdir()
    (package / "probe.py").write_text('self.console.print("结果是 PASS")\n', encoding="utf-8")
    component = tmp_path / "component.tsx"
    component.write_text("const copy = { title: '候选版本' };\n", encoding="utf-8")

    findings = check_terms(tmp_path)

    assert {(item.path, item.line) for item in findings} == {
        ("docs/probe.md", 1),
        ("fundev/probe.py", 1),
        ("component.tsx", 1),
    }


def _create_git_file_states(root: Path) -> None:
    subprocess.run(["git", "init", "--quiet"], cwd=root, check=True, capture_output=True)
    for name in ("tracked.md", "untracked.md", "ignored.md"):
        (root / name).write_text("候选版本\n", encoding="utf-8")
    (root / ".gitignore").write_text("ignored.md\n", encoding="utf-8")
    subprocess.run(
        ["git", "add", "tracked.md", ".gitignore"],
        cwd=root,
        check=True,
        capture_output=True,
    )


def test_git_file_states_scan_tracked_and_untracked_but_skip_ignored(tmp_path):
    _create_git_file_states(tmp_path)

    findings = check_terms(tmp_path)

    assert {(item.path, item.line) for item in findings} == {
        ("tracked.md", 1),
        ("untracked.md", 1),
    }


def _remove_readonly(action, path: str, _exc_info) -> None:
    Path(path).chmod(0o666)
    action(path)


def test_no_git_fallback_scans_ignored_files_as_well(tmp_path):
    _create_git_file_states(tmp_path)
    assert {(item.path, item.line) for item in check_terms(tmp_path)} == {
        ("tracked.md", 1),
        ("untracked.md", 1),
    }

    shutil.rmtree(tmp_path / ".git", onerror=_remove_readonly)
    findings = check_terms(tmp_path)

    assert {(item.path, item.line) for item in findings} == {
        ("tracked.md", 1),
        ("untracked.md", 1),
        ("ignored.md", 1),
    }


def test_noncurrent_local_state_and_archived_changes_are_not_scanned(tmp_path):
    docs = tmp_path / "docs"
    docs.mkdir()
    (docs / "current.md").write_text("候选版本\n", encoding="utf-8")
    archive = tmp_path / ".archive" / "changes" / "old"
    archive.mkdir(parents=True)
    (archive / "validation.md").write_text("候选版本\n", encoding="utf-8")
    local = tmp_path / ".local-state"
    local.mkdir()
    (local / "SESSION_BRIEF.md").write_text("# local state\n", encoding="utf-8")
    (local / "report.md").write_text("候选版本\n", encoding="utf-8")

    findings = check_terms(tmp_path)

    assert {(item.path, item.line) for item in findings} == {("docs/current.md", 1)}


def test_version_rule_catches_synthetic_runtime_drift(tmp_path):
    (tmp_path / "pyproject.toml").write_text('[project]\nversion = "1.0.0"\n', encoding="utf-8")
    (tmp_path / "fundev.yaml").write_text("version: 1.0.0\n", encoding="utf-8")
    package = tmp_path / "fundev" / "skills"
    package.mkdir(parents=True)
    (tmp_path / "fundev" / "__init__.py").write_text('__version__ = "2.0.0"\n', encoding="utf-8")
    (package / "skill_template.py").write_text(
        "from .. import __version__\nFUNDEV_VERSION = __version__\n",
        encoding="utf-8",
    )

    findings = check_version(tmp_path)

    assert {(item.path, item.line) for item in findings} == {
        ("pyproject.toml", 2),
        ("fundev/__init__.py", 1),
    }


def test_generated_rule_catches_synthetic_byte_drift(tmp_path):
    scripts = tmp_path / "scripts"
    scripts.mkdir()
    sync_source = ROOT / "scripts" / "sync_super_dev_skills.py"
    sync_copy = scripts / sync_source.name
    sync_copy.write_bytes(sync_source.read_bytes())
    spec = importlib.util.spec_from_file_location("_probe_skill_sync", sync_copy)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    module.write_surfaces()
    drift = tmp_path / ".claude" / "skills" / "fundev" / "SKILL.md"
    drift.write_text(drift.read_text(encoding="utf-8") + "\nsynthetic drift\n", encoding="utf-8")

    findings = check_generated(tmp_path)

    assert (".claude/skills/fundev/SKILL.md", 1) in {(item.path, item.line) for item in findings}
