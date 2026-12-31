"""Scoring, input identity and read-only console regressions."""

import json
from pathlib import Path

from fundev.evidence_identity import attach_evidence_identity
from fundev.reviewers.quality_gate import (
    CheckStatus,
    QualityCheck,
    QualityGateChecker,
    QualityGateResult,
)
from fundev.reviewers.quality_records import read_quality_record, save_quality_record
from fundev.reviewers.quality_scope import component_checks, component_paths


def put(root: Path, label: str, text: str):
    path = root / label
    path.parent.mkdir(exist_ok=True, parents=True)
    path.write_text(text, encoding="utf-8")
    return path


def checker(root):
    put(root, "fundev.yaml", "name: demo\nfrontend: none\nplatform: cli\ndatabase: none\n")
    return QualityGateChecker(
        root, "demo", {"platform": "cli", "backend": "python", "frontend": "none"}
    )


def test_existing_python_and_composite_project(tmp_path):
    assert checker(tmp_path).is_zero_to_one
    put(tmp_path, "pyproject.toml", '[project.scripts]\ndemo="demo.cli:main"')
    put(tmp_path, "demo/web/api.py", "def status(): return True")
    put(tmp_path, "demo/web/frontend/package.json", '{"name":"demo"}')
    put(tmp_path, "plugins/tool/.claude-plugin/plugin.json", "{}")
    c = checker(tmp_path)
    assert not c.is_zero_to_one
    assert set(c.surfaces) == {"cli", "web", "api", "plugins"}
    assert all(
        row.status == CheckStatus.BLOCKED for row in component_checks(tmp_path, "demo", c.surfaces)
    )


def test_not_applicable_and_hints_never_award_points(tmp_path):
    c = checker(tmp_path)
    rows = [
        c._check_schema_drift(),
        c._check_launch_rehearsal(),
        c._check_rehearsal_verification_report(),
        QualityCheck("hint", "knowledge_base", "", CheckStatus.PASSED, 100),
    ]
    assert not c._score_bearing_checks(rows)
    measured = QualityCheck("a", "testing", "data", CheckStatus.FAILED, 40, 2.0)
    assert c._calculate_weighted_score(rows + [measured]) == 40
    result = QualityGateResult(False, 40, 40, checks=rows + [measured], _advice_prepared=True)
    breakdown = result.breakdown()
    assert all(r["lost_points"] is None for r in breakdown[:-1])
    assert breakdown[-1]["lost_points"] == 60
    assert "不适用" in result.to_markdown()


def test_concise_document_and_empty_repetition(tmp_path):
    c = checker(tmp_path)
    concise = """用户希望减少在不同项目间切换时的误操作。
目标是明确区分控制台运行和命令行的开发进度。
运行报告时显示本次真正检查的项目。
验收时两份报告应能分别还原当时的项目与版本。
未验证时不得将结果写为通过。"""
    assert c._check_document_depth(concise, "prd")[0] >= 80
    assert (
        c._check_document_depth(
            "## 产品愿景\n## 功能需求\n## 验收标准\n" + "用户功能需求说明\n" * 150, "prd"
        )[0]
        < 60
    )


def test_unrelated_reports_never_supply_current_score(tmp_path):
    c = checker(tmp_path)
    for label in ("foreign", "demo-archive"):
        put(
            tmp_path, f"output/{label}-pipeline-metrics.json", '{"success":true,"success_rate":100}'
        )
        put(tmp_path, f".fundev/changes/{label}/tasks.md", "- [x] **1.1: archived**\n")
        put(tmp_path, f"output/{label}-host-compatibility.json", "{}")
        put(tmp_path, f"output/knowledge-cache/{label}-knowledge-bundle.json", "{}")
    assert c._quality_change() is None
    assert c._quality_artifact("pipeline-metrics.json") is None
    assert c._check_pipeline_observability().status != CheckStatus.PASSED
    assert c._check_spec_task_completion().status == CheckStatus.UNVERIFIED
    assert c._check_spec_code_consistency().status == CheckStatus.UNVERIFIED


def test_component_report_rejects_moved_or_changed_evidence(tmp_path):
    checker(tmp_path)
    surfaces = {"cli": "pyproject.toml", "web": "web/package.json"}
    paths = component_paths(tmp_path, "demo")
    paths[0].parent.mkdir(parents=True)
    for key in surfaces:
        paths[0].with_name(key + ".xml").write_text(
            f'<testsuite tests="1" failures="0" errors="0" skipped="0" time="1"><testcase name="test_{key}"/></testsuite>'
        )
    data = attach_evidence_identity(
        {"target": "demo", "passed": True, "suites": {k: [f"test_{k}"] for k in surfaces}},
        project_dir=tmp_path,
        artifact_name="component-tests",
        dependencies=paths[1:],
    )
    paths[0].write_text(json.dumps(data))
    assert all(c.status == CheckStatus.PASSED for c in component_checks(tmp_path, "demo", surfaces))
    paths[0].write_text(json.dumps({**data, "passed": False}))
    assert all(
        c.status == CheckStatus.BLOCKED for c in component_checks(tmp_path, "demo", surfaces)
    )
    paths[0].write_text(json.dumps(data))
    paths[1].write_text("changed")
    assert all(
        c.status == CheckStatus.BLOCKED for c in component_checks(tmp_path, "demo", surfaces)
    )


def make_report(root, score=85.0):
    check = QualityCheck(
        "文档",
        "documentation",
        "需求与验收",
        CheckStatus.WARNING,
        int(score),
        2,
        details="未覆盖失败分支",
    )
    result = QualityGateResult(
        False,
        int(score),
        score,
        checks=[check],
        threshold=90,
        summary_context={"project_name": "demo", "work_item_id": ""},
    )
    data = attach_evidence_identity(
        result.to_dict(),
        project_dir=root,
        artifact_name="quality-gate",
        dependencies=[root / "fundev.yaml"],
    )
    save_quality_record(root, root / "output/demo-quality-gate.json", data)


def test_quality_read_only_history_and_stale(tmp_path):
    checker(tmp_path)
    assert read_quality_record(tmp_path)["state"] == "missing"
    make_report(tmp_path, 81.0)
    make_report(tmp_path, 85.0)
    report = read_quality_record(tmp_path)
    assert report["state"] == "current"
    assert [r["score"] for r in report["history"]] == [81, 85]
    put(tmp_path, "src/main.py", "print(3)")
    assert read_quality_record(tmp_path)["state"] == "stale"
    p = tmp_path / "output/demo-quality-gate.json"
    raw = json.loads(p.read_text(encoding="utf-8"))
    raw["gate_score"] = 100
    p.write_text(json.dumps(raw))
    assert read_quality_record(tmp_path)["state"] == "invalid"


def test_console_authorization_and_project_isolation(tmp_path, monkeypatch):
    from fastapi.testclient import TestClient

    from fundev.web.api import app

    checker(tmp_path)
    monkeypatch.chdir(tmp_path)
    monkeypatch.setenv("FUNDEV_API_KEY", "qa-fixture")
    make_report(tmp_path)
    files = {p: p.read_bytes() for p in tmp_path.rglob("*") if p.is_file()}
    with TestClient(app) as client:
        assert client.get("/api/quality/report").status_code == 401
        client.headers["X-Fundev-Key"] = "qa-fixture"
        assert client.get("/api/quality/report").json()["score"] == 85
        assert client.get("/api/v1/quality/report?project_dir=..").status_code == 400
    assert all(p.read_bytes() == b for p, b in files.items())


def test_chinese_requirements_use_real_definitions_and_no_duplicate_paths(tmp_path):
    from fundev.reviewers.spec_compliance import run_spec_compliance

    tick = chr(96)
    put(
        tmp_path,
        "output/demo-prd.md",
        f"## 功能需求\n- 确认后读取本次项目的结果 {tick}service.py#load_report{tick}\n",
    )
    put(tmp_path, "service.py", "def load_report():\n    return 'sample'\n")
    put(tmp_path, "docs/example.html", "load_report service")
    report = run_spec_compliance(tmp_path, persist=False)
    assert report.total_requirements == 1 and report.found == 1
    put(tmp_path, "service.py", "# def load_report():\nvalue = 3\n")
    report = run_spec_compliance(tmp_path, persist=False)
    assert report.total_requirements == 1 and report.missing == 1


def test_nested_frontend_and_python_runtime_are_detected(tmp_path):
    from fundev.reviewers.architecture_drift import run_architecture_drift

    put(tmp_path, "pyproject.toml", '[project]\nrequires-python=">=3.12"\n')
    put(tmp_path, "demo/web/frontend/package.json", '{"dependencies":{"react":"19.0.0"}}')
    put(tmp_path, "demo/data.py", "import sqlite3\n")
    put(tmp_path, "output/demo-architecture.md", "## 技术栈\nPython React SQLite")
    result = run_architecture_drift(tmp_path, persist=False)
    assert {"Python", "SQLite", "React 19.0.0"} <= set(result.actual_tech_stack)


def test_project_verification_requires_exact_confirmed_target(tmp_path):
    import pytest

    from fundev.work_item_identity import bind_standard_work_item, start_standard_work_item
    from fundev.workflow_guard import WorkflowGateError, save_bound_docs_confirmation
    from scripts.verify_fundev_project import verification_target

    put(tmp_path, "fundev.yaml", "name: fundev\nplatform: cli\nfrontend: none\n")
    assert verification_target(tmp_path) == "fundev"
    start_standard_work_item(tmp_path, "test-scope")
    with pytest.raises(ValueError):
        verification_target(tmp_path, "test-scope")
    for suffix in ("prd", "architecture", "uiux", "research"):
        put(tmp_path, f"output/test-scope-{suffix}.md", f"# {suffix}\n")
    save_bound_docs_confirmation(tmp_path, {"status": "confirmed", "actor": "pytest"})
    put(tmp_path, ".fundev/changes/test-scope/proposal.md", "# Scope\n")
    bind_standard_work_item(tmp_path, "test-scope")
    assert verification_target(tmp_path, "test-scope") == "test-scope"
    for other in ("", "another"):
        with pytest.raises(ValueError):
            verification_target(tmp_path, other)
    put(tmp_path, "output/test-scope-prd.md", "# Revised\n")
    with pytest.raises(WorkflowGateError):
        verification_target(tmp_path, "test-scope")


def test_git_ceiling_does_not_mask_new_repo_or_override(tmp_path, monkeypatch):
    import subprocess

    from fundev.utils.git_context import outside_git_repository

    root = tmp_path / "nested"
    root.mkdir()
    for key in ("GIT_DIR", "GIT_WORK_TREE", "GIT_COMMON_DIR"):
        monkeypatch.delenv(key, raising=False)
    monkeypatch.setenv("GIT_CEILING_DIRECTORIES", str(tmp_path.resolve()))
    assert outside_git_repository(root)
    assert not outside_git_repository(tmp_path)
    monkeypatch.setenv("GIT_DIR", str(tmp_path / "elsewhere"))
    assert not outside_git_repository(root)
    monkeypatch.delenv("GIT_DIR")
    subprocess.run(["git", "init", "-q"], cwd=root, check=True)
    assert not outside_git_repository(root)
    below = root / "app"
    below.mkdir()
    assert not outside_git_repository(below)


def test_quality_dependency_order_matches_the_writer_and_rejects_changed_inputs(
    tmp_path, monkeypatch
):
    from types import SimpleNamespace

    from fundev import normalization
    from fundev.reviewers import fresh_verification_evidence as fresh

    checker(tmp_path)
    rule = put(tmp_path, "rules.md", "rule")
    receipt = put(tmp_path, "output/run.json", "valid")
    monkeypatch.setattr(
        normalization, "inspect_project", lambda *a, **k: SimpleNamespace(dependencies={rule})
    )
    monkeypatch.setattr(fresh, "fresh_verification_required", lambda _: True)
    monkeypatch.setattr(
        fresh,
        "inspect_current_fresh_verification",
        lambda _: SimpleNamespace(dependencies=[receipt]),
    )
    options = dict(project_name="demo", frontend_required=False)
    writer = [
        *fresh.quality_evidence_dependency_paths(
            tmp_path, include_fresh_verification=False, **options
        ),
        receipt,
    ]
    reader = fresh.quality_evidence_dependency_paths(tmp_path, **options)
    assert reader == writer
    raw = attach_evidence_identity(
        {"passed": True}, project_dir=tmp_path, artifact_name="quality-gate", dependencies=writer
    )
    assert fresh.stored_quality_evidence_dependencies(tmp_path, raw)[1] == "matched"
    receipt.write_text("changed", encoding="utf-8")
    assert fresh.stored_quality_evidence_dependencies(tmp_path, raw)[1] == "digest_mismatch"


def test_component_verification_uses_confirmed_change_files_not_product_copies(tmp_path):
    import pytest

    from fundev.work_item_identity import bind_standard_work_item
    from fundev.workflow_guard import WorkflowGateError, save_bound_docs_confirmation
    from scripts.verify_fundev_project import sync_documents

    put(tmp_path, "fundev.yaml", "name: fundev\nplatform: cli\nfrontend: none\n")
    put(tmp_path, "pyproject.toml", '[project]\nversion = "1.0.0"\n')
    from fundev.work_item_identity import start_standard_work_item

    start_standard_work_item(tmp_path, "case")
    for kind in ("research", "prd", "architecture", "uiux"):
        put(tmp_path, f"docs/product/fundev-{kind}.md", f"# full {kind}\n产品版本：1.0.0\n")
        put(tmp_path, f"output/case-{kind}.md", f"# case {kind}\n产品版本：1.0.0\n")
    save_bound_docs_confirmation(tmp_path, {"status": "confirmed", "actor": "pytest"})
    put(tmp_path, ".fundev/changes/case/proposal.md", "# Scope\n")
    bind_standard_work_item(tmp_path, "case")
    sync_documents(tmp_path, prefix="case")
    with pytest.raises(ValueError):
        sync_documents(tmp_path, write=True, prefix="case")
    with pytest.raises(ValueError):
        sync_documents(tmp_path, prefix="wrong")
    put(tmp_path, "output/case-research.md", "tampered")
    with pytest.raises(WorkflowGateError):
        sync_documents(tmp_path, prefix="case")
    assert (tmp_path / "output/case-research.md").read_text() == "tampered"
    sync_documents(tmp_path, write=True)
    put(tmp_path, "output/fundev-research.md", "changed")
    with pytest.raises(ValueError):
        sync_documents(tmp_path)
