"""Bound reports must tell the same story to every consumer."""

import json
from pathlib import Path

import pytest

from fundev.artifact_utils import latest_artifact
from fundev.deployers.rehearsal_runner import LaunchRehearsalRunner
from fundev.evidence_identity import attach_evidence_identity
from fundev.proof_pack import ProofPackBuilder
from fundev.release_readiness import ReleaseReadinessEvaluator
from fundev.reviewers.fresh_verification_evidence import (
    quality_evidence_dependency_paths,
    stored_quality_evidence_dependencies,
)
from fundev.reviewers.quality_gate import CheckStatus, QualityCheck, QualityGateResult
from fundev.reviewers.quality_records import (
    quality_report_problem,
    read_quality_record,
    save_quality_record,
)
from fundev.reviewers.redteam import (
    RedTeamReport,
    current_redteam_report,
    load_current_redteam_evidence,
    write_redteam_report,
)
from fundev.workflow_state import detect_pipeline_summary
from scripts.verify_fundev_project import write_execution_report
from tests.unit.test_quality_scope import checker, put


def save_gate(root: Path, *, failed: bool = False) -> Path:
    checks = [QualityCheck("版本", "documentation", "版本一致", CheckStatus.PASSED, 96)]
    failures = []
    if failed:
        checks.append(
            QualityCheck("必检", "external_review", "独立复审未通过", CheckStatus.FAILED, 0, 0)
        )
        failures.append("[external_review] 独立复审未通过")
    data = QualityGateResult(
        not failed,
        96,
        96,
        checks=checks,
        threshold=90,
        critical_failures=failures,
        summary_context={"project_name": "demo", "work_item_id": ""},
    ).to_dict()
    payload = attach_evidence_identity(
        data,
        project_dir=root,
        artifact_name="quality-gate",
        dependencies=quality_evidence_dependency_paths(
            root, project_name="demo", frontend_required=False
        ),
    )
    path = root / "output/demo-quality-gate.json"
    save_quality_record(root, path, payload)
    return path


def test_similar_work_item_never_proves_a_gate(tmp_path):
    checker(tmp_path)
    from fundev.review_state import save_workflow_state

    put(tmp_path, ".fundev/changes/demo/proposal.md", "# Demo")
    save_workflow_state(
        tmp_path,
        {
            "status": "quality",
            "work_item_id": "demo",
            "binding_status": "bound",
            "artifact_prefix": "demo",
            "active_change_id": "demo",
        },
    )
    out = tmp_path / "output"
    target = put(tmp_path, "output/demo-quality-gate.md", "未通过")
    put(tmp_path, "output/demo-archive-quality-gate.md", "通过")
    put(tmp_path, "output/demo-archive-quality-gate.json", '{"passed":true}')
    assert (
        latest_artifact(out, "*-quality-gate.md", preferred_prefix="demo", strict_prefix=True)
        == target
    )
    assert (
        latest_artifact(out, "*-quality-gate.json", preferred_prefix="demo", strict_prefix=True)
        is None
    )
    assert ProofPackBuilder(tmp_path)._quality_gate_artifact().status != "ready"
    assert (
        "quality gate evidence identity missing"
        in ReleaseReadinessEvaluator(tmp_path)._check_delivery_closure().detail
    )
    assert not ReleaseReadinessEvaluator(tmp_path)._check_delivery_closure().passed


def test_all_readers_reject_a_contradictory_success(tmp_path):
    checker(tmp_path)
    put(tmp_path, "output/demo-prd.md", "# Demo")
    path = save_gate(tmp_path, failed=True)
    assert read_quality_record(tmp_path)["state"] == "current"
    data = json.loads(path.read_text(encoding="utf8"))
    data.update(status="PASS", passed=True)
    path.write_text(json.dumps(data), encoding="utf8")
    assert read_quality_record(tmp_path)["state"] == "invalid"
    assert not LaunchRehearsalRunner(tmp_path, "demo", "github")._check_quality_gate_report().passed
    assert not detect_pipeline_summary(tmp_path)["artifacts"]["quality"]
    assert ProofPackBuilder(tmp_path)._quality_gate_artifact().status == "pending"
    assert (
        "quality gate failed"
        in ReleaseReadinessEvaluator(tmp_path)._check_delivery_closure().detail
    )
    data["evidence_envelope"]["status"] = "PASS"
    assert quality_report_problem(data)
    data["critical_failures"] = []
    assert quality_report_problem(data)
    data["checks"].pop()
    assert not quality_report_problem(data)
    data["threshold"] = 97
    assert quality_report_problem(data)


@pytest.mark.parametrize("change", ["candidate", "source", "markdown", "missing", "conflict"])
def test_current_redteam_requires_the_bound_pair(tmp_path, change):
    gate = checker(tmp_path)
    put(tmp_path, "output/demo-prd.md", "# Demo")
    md, raw = write_redteam_report(tmp_path, "demo", RedTeamReport(project_name="demo"))
    assert current_redteam_report(tmp_path, "demo").passed
    assert load_current_redteam_evidence(tmp_path, "demo").passed
    assert ProofPackBuilder(tmp_path)._redteam_artifact().status == "ready"
    if change == "source":
        put(tmp_path, "src/app.py", "print(1)")
    elif change == "markdown":
        md.write_text("changed", encoding="utf8")
    elif change == "missing":
        raw.unlink()
    else:
        data = json.loads(raw.read_text(encoding="utf8"))
        if change == "candidate":
            data["evidence_identity"]["candidate_digest"] = "wrong"
        else:
            data["passed"] = False
        raw.write_text(json.dumps(data), encoding="utf8")
    assert current_redteam_report(tmp_path, "demo") is None
    assert not LaunchRehearsalRunner(tmp_path, "demo", "github")._check_redteam_report().passed
    assert ProofPackBuilder(tmp_path)._redteam_artifact().status != "ready"
    assert "redteam" in ReleaseReadinessEvaluator(tmp_path)._check_delivery_closure().detail
    if change == "candidate":
        result = gate.check()
        assert not result.passed
        assert any(c.name == "红队报告有效性" for c in result.blocked_checks)


def test_pipeline_metrics_invalidate_current_results_on_add_edit_or_delete(tmp_path):
    checker(tmp_path)
    put(tmp_path, "output/demo-prd.md", "# Demo")
    path = save_gate(tmp_path)
    assert read_quality_record(tmp_path)["state"] == "current"
    metrics = put(tmp_path, "output/demo-pipeline-metrics.json", '{"success":true}')
    assert read_quality_record(tmp_path)["state"] == "stale"
    save_gate(tmp_path)
    data = json.loads(path.read_text(encoding="utf8"))
    assert read_quality_record(tmp_path)["state"] == "current"
    metrics.write_text('{"success":false}', encoding="utf8")
    assert stored_quality_evidence_dependencies(tmp_path, data)[1] != "matched"
    assert read_quality_record(tmp_path)["state"] == "stale"
    assert ProofPackBuilder(tmp_path)._quality_gate_artifact().status == "pending"
    metrics.unlink()
    assert read_quality_record(tmp_path)["state"] == "stale"


def test_rerun_preserves_review_but_never_promotes_old_approval(tmp_path):
    path = tmp_path / "report.md"
    body = "# Record\n\n当前代码版本 sha256:one\n"
    review = "## 宿主补充自检（交付前必做）\n原始反馈"
    path.write_text(body + "\n" + review, encoding="utf8")
    write_execution_report(path, body, "sha256:one")
    assert path.read_text(encoding="utf8").count(review) == 1
    write_execution_report(path, body.replace("one", "two"), "sha256:two")
    assert review not in path.read_text(encoding="utf8")
    archived = list((tmp_path / "task-execution-history").glob("*.md"))
    assert len(archived) == 1 and review in archived[0].read_text(encoding="utf8")


def test_redteam_total_failure_remains_a_gate_failure(tmp_path):
    from fundev.reviewers.redteam import SecurityIssue

    gate = checker(tmp_path)
    report = RedTeamReport(project_name="demo", pass_threshold=70)
    report.security_issues = [
        SecurityIssue(
            severity="medium", category="check", description=f"risk {i}", recommendation="fix"
        )
        for i in range(7)
    ]
    assert not report.passed
    result = gate.check(report)
    assert not result.passed
    assert any("红队审查未通过" in failure for failure in result.critical_failures)


@pytest.mark.parametrize("outcome", ["passed", "incomplete", "failed", "skipped"])
def test_final_package_and_rehearsal_use_recomputed_gate(tmp_path, monkeypatch, outcome):
    from types import SimpleNamespace

    from fundev import deployers
    from fundev.cli_pipeline_runtime_mixin import _refresh_delivery_evidence

    events = []
    gate = put(tmp_path, "output/demo-quality-gate.json", "final")

    def package(self, cicd_platform):
        events.append(("package", gate.read_text(encoding="utf-8")))
        return {"status": "incomplete" if outcome == "incomplete" else "ready"}

    def check(self):
        assert events == [("package", "final")]
        events.append(("run", gate.read_text(encoding="utf-8")))
        return SimpleNamespace(passed=outcome != "failed")

    monkeypatch.setattr(deployers.DeliveryPackager, "package", package)
    monkeypatch.setattr(deployers.LaunchRehearsalRunner, "run", check)
    monkeypatch.setattr(
        deployers.LaunchRehearsalRunner,
        "write",
        lambda self, result: events.append(("written", result.passed)),
    )

    def refresh():
        return _refresh_delivery_evidence(
            tmp_path, "demo", "github", verify_rehearsal=outcome != "skipped"
        )

    if outcome in {"incomplete", "failed"}:
        with pytest.raises(RuntimeError):
            refresh()
    else:
        assert refresh()["status"] == "ready"
    if outcome in {"incomplete", "skipped"}:
        assert events == [("package", "final")]
    else:
        assert events[-1] == ("written", outcome == "passed")
