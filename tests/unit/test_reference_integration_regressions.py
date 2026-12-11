"""Regressions for confirmed reference integration defects, not a general audit."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from fundev.parking_lot import ParkingLotRegister, scan_core_docs_for_untracked_deferrals


def bind(root: Path, work_item: str = "demo") -> None:
    directory = root / ".fundev" / "changes" / work_item
    directory.mkdir(parents=True, exist_ok=True)
    (root / ".fundev" / "workflow-state.json").write_text(
        json.dumps(
            {
                "work_item_id": work_item,
                "active_change_id": work_item,
                "artifact_prefix": work_item,
                "binding_status": "bound",
                "status": "spec",
            }
        ),
        encoding="utf-8",
    )


def pending(root: Path):
    bind(root)
    (root / "output").mkdir()
    arch = root / "output" / "demo-architecture.md"
    arch.write_text("# Architecture\n\n## Cache\nOriginal decision.\n", encoding="utf-8")
    register = ParkingLotRegister()
    register.add_item(
        "Cache", "Need benchmark", "Benchmark complete", "Single node", project_dir=root
    )
    return register, arch


@pytest.mark.parametrize(
    "target", ["README.md", "output/old-spec.md", "output/old-architecture.md"]
)
def test_c01_unrelated_documents_cannot_close(tmp_path, target):
    register, _ = pending(tmp_path)
    (tmp_path / target).write_text("Final decision.\n", encoding="utf-8")
    with pytest.raises(ValueError):
        register.resolve_item("PARK-001", "Final decision.", target, project_dir=tmp_path)


def test_c01_new_bound_decision_and_c02_current_body(tmp_path):
    register, _ = pending(tmp_path)
    target = ".fundev/changes/demo/decisions/cache.md"
    decision = tmp_path / target
    decision.parent.mkdir()
    decision.write_text("# Cache\nUse Redis Cluster.\n", encoding="utf-8")
    assert register.resolve_item("PARK-001", "Use Redis Cluster.", target, project_dir=tmp_path)
    assert not register.validate_compliance(tmp_path)
    decision.write_text(
        "# Cache\nUse Redis Cluster.\n\n## Editorial\nReviewed on Friday.\n", encoding="utf-8"
    )
    assert not register.validate_compliance(tmp_path)
    decision.write_text("# Cache\nDecision withdrawn.\n", encoding="utf-8")
    assert register.validate_compliance(tmp_path)
    register.save(tmp_path)
    from fundev.parking_lot import summarize_parking_lot

    summary = summarize_parking_lot(tmp_path, artifact_prefix="demo")
    assert summary["resolved_count"] == 0
    assert summary["invalid_closed_ids"] == ["PARK-001"]


def test_c01_existing_nested_decision_requires_actual_update(tmp_path):
    bind(tmp_path)
    doc = tmp_path / ".fundev/changes/demo/decisions/cache/choice.md"
    doc.parent.mkdir(parents=True)
    doc.write_text("# Cache\nUse Redis Cluster.\n", encoding="utf-8")
    register = ParkingLotRegister()
    register.add_item("Cache", "Need evidence", "Benchmark", "Local cache", project_dir=tmp_path)
    with pytest.raises(ValueError, match="未发生内容更新"):
        register.resolve_item(
            "PARK-001",
            "Use Redis Cluster.",
            doc.relative_to(tmp_path).as_posix(),
            project_dir=tmp_path,
        )


def test_c01_notes_must_correspond_to_written_decision(tmp_path):
    register, arch = pending(tmp_path)
    arch.write_text("# Architecture\n## Cache\nUnrelated spelling edit.\n", encoding="utf-8")
    with pytest.raises(ValueError):
        register.resolve_item(
            "PARK-001",
            "Use Redis Cluster.",
            "output/demo-architecture.md#Cache",
            project_dir=tmp_path,
        )


def test_c02_restored_baseline_is_not_closed(tmp_path):
    register, arch = pending(tmp_path)
    original = arch.read_text(encoding="utf-8")
    arch.write_text("# Architecture\n## Cache\nUse Redis Cluster.\n", encoding="utf-8")
    register.resolve_item(
        "PARK-001", "Use Redis Cluster.", "output/demo-architecture.md#Cache", project_dir=tmp_path
    )
    arch.write_text(original, encoding="utf-8")
    assert register.validate_compliance(tmp_path)


@pytest.mark.parametrize(
    "text,blocked",
    [
        ("本产品管理 TODO 列表并允许用户完成或删除待办。", False),
        ("数据库：TBD", True),
        ("TODO: choose database", True),
        ("[待定]", True),
    ],
)
def test_c03_placeholder_context(tmp_path, text, blocked):
    (tmp_path / "output").mkdir()
    (tmp_path / "output/demo-prd.md").write_text(text, encoding="utf-8")
    assert bool(scan_core_docs_for_untracked_deferrals(tmp_path, artifact_prefix="demo")) is blocked


def test_c04_parking_console_data_exposes_pending_invalid_and_leak_location(tmp_path, monkeypatch):
    from fastapi.testclient import TestClient

    from fundev.web.api import app

    register, arch = pending(tmp_path)
    register.save(tmp_path)
    monkeypatch.chdir(tmp_path)
    client = TestClient(app)

    response = client.get("/api/parking-lot")
    assert response.status_code == 200
    assert response.json()["items"][0]["status"] == "pending"
    assert response.json()["items"][0]["resolution_valid"] is True

    target = arch.relative_to(tmp_path).as_posix()
    arch.write_text("# Architecture\n## Cache\nUse Redis Cluster.\n", encoding="utf-8")
    assert register.resolve_item(
        "PARK-001", "Use Redis Cluster.", f"{target}#Cache", project_dir=tmp_path
    )
    register.save(tmp_path)
    arch.write_text("# Architecture\n## Cache\n数据库：TBD\n", encoding="utf-8")

    response = client.get("/api/parking-lot")
    assert response.status_code == 200
    payload = response.json()
    assert payload["items"][0]["status"] == "resolved"
    assert payload["items"][0]["resolution_valid"] is False
    assert [(leak["file"], leak["line"]) for leak in payload["core_doc_leaks"]] == [(target, 3)]


@pytest.mark.parametrize("current_leak", [False, True])
def test_c07_scaffold_scopes_current_bound_docs(tmp_path, monkeypatch, current_leak):
    from fundev.cli import FundevCLI
    from fundev.specs.generator import SpecGenerator

    bind(tmp_path)
    (tmp_path / "output").mkdir()
    (tmp_path / "output/old-prd.md").write_text("Database: TBD", encoding="utf-8")
    (tmp_path / "output/demo-prd.md").write_text(
        "Database: TBD" if current_leak else "Database: SQLite", encoding="utf-8"
    )
    called = []
    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr(
        SpecGenerator, "scaffold_change_artifacts", lambda *a, **k: called.append(True) or {}
    )
    assert FundevCLI().run(["spec", "scaffold", "demo"]) == (1 if current_leak else 0)
    assert bool(called) is not current_leak


@pytest.mark.parametrize(
    "source,blocked",
    [
        (
            '@pytest.mark.skipif("False", reason="platform")\ndef test_ok():\n    assert True\n',
            False,
        ),
        (
            'pytestmark = pytest.mark.skip(reason="broken")\ndef test_hidden():\n    assert False\n',
            True,
        ),
        ("def test_nested():\n    def helper():\n        assert True\n", True),
        ("def test_approx():\n    pytest.approx(42)\n", True),
        ('@pytest.mark.parametrize("x", [1])\ndef test_empty(x):\n    pass\n', True),
        ("def test_helper():\n    def helper():\n        assert True\n    helper()\n", False),
    ],
)
def test_c05_c06_python_test_body(tmp_path, source, blocked):
    from fundev.reviewers.test_integrity import TestIntegrityChecker

    path = tmp_path / "test_sample.py"
    path.write_text(source, encoding="utf-8")
    violations = TestIntegrityChecker.scan_file(path)
    assert any(v.severity == "error" for v in violations) is blocked


@pytest.mark.parametrize(
    "source,blocked",
    [
        (
            'test("works", () => { test.skip(browserName === "webkit", "unsupported"); expect(1).toBe(1); });',
            False,
        ),
        ('test("works", () => { expect("it.skip(1)").toBe("it.skip(1)"); });', False),
        ('test("empty", () => {});', True),
        ('it.skip("hidden", () => { expect(1).toBe(1); });', True),
    ],
)
def test_c05_c06_js_lexical_body_and_jsx_discovery(tmp_path, source, blocked):
    from fundev.reviewers.test_integrity import TestIntegrityChecker

    path = tmp_path / "button.test.jsx"
    path.write_text(source, encoding="utf-8")
    report = TestIntegrityChecker.scan_project(tmp_path)
    assert report.scanned_files_count == 1
    assert report.passed is not blocked


@pytest.mark.parametrize(
    "source,accepted",
    [
        ("REF-014", True),
        ("", True),
        ("REF-999", False),
        ("REF-014$(printf BAD)", False),
        ('REF-014"; printf BAD', False),
    ],
)
def test_c09_workflow_inputs_are_data(tmp_path, source, accepted):
    import os
    import shutil
    import subprocess

    import yaml

    root = Path(__file__).resolve().parents[2]
    config = yaml.safe_load(
        (root / ".github/workflows/reference-watch.yml").read_text(encoding="utf-8")
    )
    step = next(s for s in config["jobs"]["inspect-upstream"]["steps"] if s.get("id") == "checker")
    script = step["run"]
    assert "${{ inputs." not in script
    assert step["env"]["SOURCE_ID"] == "${{ inputs.source_id }}"
    env = {**os.environ, "SOURCE_ID": source, "UPDATE_BASELINE": "true", "MSYS2_ARG_CONV_EXCL": "*"}
    proc = subprocess.run(
        [
            shutil.which("bash"),
            "--noprofile",
            "--norc",
            "-c",
            'python() { printf "%s\\0" "$@"; };\n' + script,
        ],
        cwd=tmp_path,
        env=env,
        capture_output=True,
    )
    assert (proc.returncode == 0) is accepted
    if accepted:
        args = proc.stdout.decode().rstrip("\0").split("\0")
        assert "--update-baseline" in args
        assert ("--source" in args) is bool(source)
        if source:
            assert args[args.index("--source") + 1] == source
