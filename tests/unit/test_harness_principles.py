"""Regression cases for stage scope, task proof, recovery, and measured costs."""

import json
import subprocess
import sys

import pytest

from fundev.harness_principles import PRINCIPLES, stage_guidance
from fundev.orchestrator.engine import Phase, PhaseResult, WorkflowContext, WorkflowEngine
from fundev.pipeline_cost import PipelineCostTracker
from fundev.session.brief import build_compact_reorient_card, pin_primary_objective
from fundev.session.handoff import save_handoff
from fundev.session_checkpoint import checkpoint_text
from fundev.specs import ChangeManager, SpecGenerator
from fundev.specs.models import Task
from fundev.specs.task_evidence import (
    inspect_active_tasks,
    review_tasks,
    sequence_loop,
    specify,
    verify_task,
)
from fundev.state_store import StateStore
from fundev.workflow_stage_truth import CANONICAL_WORKFLOW_STAGE_CHAIN, JAM_WORKFLOW_STAGE_CHAIN
from tests.support.workflow_reliability import prepare_work_item


def test_stage_scope():
    from fundev.normalization import STAGES, handoff

    stages = set(CANONICAL_WORKFLOW_STAGE_CHAIN) | set(JAM_WORKFLOW_STAGE_CHAIN)
    assert all(stage_guidance(stage) for stage in stages)
    assert len(PRINCIPLES) == 12
    assert stage_guidance("qa") == stage_guidance("quality")
    assert stage_guidance("unknown") == ""
    assert PRINCIPLES["loop"] in stage_guidance("build_fullstack")
    assert PRINCIPLES["review"] in stage_guidance("quality")
    assert PRINCIPLES["cost"] in stage_guidance("architecture")
    assert PRINCIPLES["review"] not in stage_guidance("research")
    assert STAGES["design"][1] not in handoff("docs", frontend=False)
    assert STAGES["design"][1] not in handoff("backend")


def tasks_at(root, *, frontend="none"):
    prepare_work_item(root, frontend=frontend)
    surface = "frontend" if frontend != "none" else "backend"
    tasks = [Task("1.1", "保存", spec_refs=["core::SAVE"]), Task("1.2", "读取")]
    for task in tasks:
        specify(task, "current", surface, [task.title + "成功"])
    sequence_loop(tasks)
    path = root / ".fundev/changes/current/tasks.md"
    path.write_text(
        "# Tasks\n\n保留用户说明\n\n" + "\n".join(t.to_markdown() for t in tasks), encoding="utf-8"
    )
    (root / "core.py").write_text("def save(): return 1\n")
    xml(root)
    return path


def xml(root, *, body="", name="test_save"):
    (root / "result.xml").write_text(
        '<testsuite tests="1" failures="0" errors="0" skipped="0" time="0.1">'
        f'<testcase name="{name}">{body}</testcase></testsuite>'
    )


def verify(root, task_id="1.1", source="core.py"):
    return verify_task(
        root, "current", task_id, report="result.xml", sources=[source], cases=["test_save"]
    )


def test_confirmed_spec_and_scope_round_trip(tmp_path):
    from tests.unit.test_dsh_spec_documents import PRD

    files = SpecGenerator.render_confirmed_change(
        "example", {"prd": PRD}, {"frontend": "react", "backend": "python"}, "revision"
    )
    manager = ChangeManager(tmp_path)
    tasks = manager._parse_tasks(files["tasks.md"])
    assert tasks[0].acceptance_criteria == ["任务被保存并显示"]
    assert tasks[0].affected_surfaces == ["frontend"] and tasks[1].affected_surfaces == ["backend"]
    assert tasks[1].dependencies == ["1.1"]
    assert tasks[2].dependencies == ["2.1"]
    tasks[0].blocked_reason = "缺少测试设备"
    out = manager._parse_tasks(manager._format_tasks(tasks))
    assert out[0] == tasks[0]
    assert "受阻" in review_tasks(tmp_path, "example", out).issues["1.1"]
    assert not review_tasks(tmp_path, "old", [Task("1", "legacy")]).issues


def test_active_dependency_evidence_rechecks(tmp_path):
    path = tasks_at(tmp_path)
    with pytest.raises(ValueError, match="前置任务"):
        verify(tmp_path, "1.2")
    proof = verify(tmp_path)
    assert "保留用户说明" in path.read_text(encoding="utf-8")
    review = inspect_active_tasks(tmp_path)
    assert review.verified == {"1.1"} and "1.2" in review.issues
    assert {proof, path, tmp_path / "result.xml", tmp_path / "core.py"} <= review.dependencies
    second = verify(tmp_path, "1.2")
    assert not inspect_active_tasks(tmp_path).issues
    second.write_bytes(proof.read_bytes())
    assert "1.2" in inspect_active_tasks(tmp_path).issues
    (tmp_path / "core.py").write_text("def save(): return 0\n")
    review = inspect_active_tasks(tmp_path)
    assert not review.verified and "前置" in review.issues["1.2"]
    xml(tmp_path)
    verify(tmp_path)
    path.write_text(
        path.read_text(encoding="utf-8").replace("保存成功", "保存可恢复"), encoding="utf-8"
    )
    assert not inspect_active_tasks(tmp_path).verified


@pytest.mark.parametrize("body", ["<failure/>", "<skipped/>", "<error/>"])
def test_inconsistent_junit_never_counts(tmp_path, body):
    tasks_at(tmp_path)
    verify(tmp_path)
    xml(tmp_path, body=body)
    with pytest.raises(ValueError):
        verify(tmp_path)
    xml(tmp_path)
    assert not inspect_active_tasks(tmp_path).verified


def test_authority_and_out_of_tree(tmp_path):
    from fundev.workflow_guard import WorkflowGateError, save_bound_docs_confirmation

    tasks_at(tmp_path)
    for source in (
        "../file.py",
        "C:/file.py",
        "/file.py",
        ".fundev/changes/current/tasks.md",
        "result.xml",
    ):
        with pytest.raises(ValueError):
            verify(tmp_path, source=source)
    xml(tmp_path, name="unrelated")
    with pytest.raises(ValueError, match="明细"):
        verify(tmp_path)
    save_bound_docs_confirmation(tmp_path, {"status": "revision_requested", "actor": "user"})
    with pytest.raises(WorkflowGateError):
        verify(tmp_path)


def test_backend_cannot_skip_preview(tmp_path):
    from fundev.workflow_guard import WorkflowGateError

    path = tasks_at(tmp_path, frontend="react")
    verify(tmp_path)
    path.write_text(
        path.read_text(encoding="utf-8").replace("frontend", "backend"), encoding="utf-8"
    )
    with pytest.raises(WorkflowGateError):
        verify(tmp_path)


def test_real_junit_and_cli(tmp_path, monkeypatch):
    from fundev.cli import FundevCLI

    path = tasks_at(tmp_path)
    monkeypatch.chdir(tmp_path)
    (tmp_path / "test_core.py").write_text(
        "from core import save\ndef test_save(): assert save()==1\n"
    )
    args = [sys.executable, "-m", "pytest", "-q", "test_core.py", "--junitxml=result.xml"]
    subprocess.run(args, check=True, timeout=45)
    command = [
        "spec",
        "verify",
        "current",
        "1.1",
        "--source",
        "core.py",
        "--source",
        "test_core.py",
        "--report",
        "result.xml",
        "--case",
        "test_save",
    ]
    assert FundevCLI().run(command) == 0
    assert "1.1" in inspect_active_tasks(tmp_path).verified
    assert path.read_text(encoding="utf-8").count("[x]") == 1
    (tmp_path / "core.py").write_text("def save(): return 100\n")
    assert subprocess.run(args, timeout=45).returncode == 1
    assert FundevCLI().run(command) == 1
    assert not inspect_active_tasks(tmp_path).verified


def test_quality_and_release_block_unverified(tmp_path):
    from fundev.release_readiness import ReleaseReadinessEvaluator
    from fundev.reviewers.quality_gate import QualityGateChecker

    tasks_at(tmp_path)
    checker = QualityGateChecker(
        project_dir=tmp_path, name="current", tech_stack={"frontend": "none", "backend": "python"}
    )
    report = checker.check()
    assert not report.passed and any(c.category == "task_acceptance" for c in report.blocked_checks)
    assert not checker._score_bearing_checks(
        [c for c in report.checks if c.category == "task_acceptance"]
    )
    check = ReleaseReadinessEvaluator(tmp_path, persist_artifacts=False)._check_compliance_closure()
    assert "未通过验收" in str(check)


def test_pressure_and_resume_keep_authority_and_scrub_secrets(tmp_path, monkeypatch):
    from fundev.orchestrator import context_compact

    tasks_at(tmp_path)
    pin_primary_objective(
        tmp_path, "恢复验证", constraints=["只改项目"], work_item_id="current", change_id="current"
    )
    store = StateStore(tmp_path)
    before = store.workflow_path.read_bytes()
    path = save_handoff(
        tmp_path,
        "switch",
        decision="复用接口，避免重复",
        risk="secret=private",
        verification="pytest 失败",
        next="修复保存",
    )
    assert store.workflow_path.read_bytes() == before
    monkeypatch.setattr(context_compact, "_DEFAULT_TOKEN_BUDGET", 1)
    context_compact.CompactEngine(tmp_path).build_context_for_phase("qa", [])
    data = path.read_text(encoding="utf-8")
    assert all(
        text in data
        for text in ("上下文预算不足", "复用接口", "修复保存", "只改项目", "保存", "pytest 失败")
    )
    assert "private" not in data and "private" not in checkpoint_text(
        "qa", {"metadata": {"token": "private"}}
    )
    assert "修复保存" in build_compact_reorient_card(tmp_path)
    store.commit_workflow({**store.load_workflow(), "status": "blocked"})
    assert "修复保存" in path.read_text(encoding="utf-8")
    from fundev.work_item_identity import start_standard_work_item

    with pytest.raises(ValueError, match="explicitly closed"):
        start_standard_work_item(tmp_path, "other")
    store.commit_workflow({**store.load_workflow(), "status": "closed"})
    start_standard_work_item(tmp_path, "other")
    assert "修复保存" not in path.read_text(encoding="utf-8")
    assert "修复保存" not in build_compact_reorient_card(tmp_path)


def test_cost_is_not_a_budget_or_a_zero(tmp_path):
    tracker = PipelineCostTracker()
    tracker.start_pipeline()
    tracker.start_phase("research")
    tracker.end_phase("research")
    tracker.record_usage(
        "qa",
        model="unpriced",
        input_tokens=1,
        output_tokens=2,
        actual_cost_usd=0,
        test_seconds=2.5,
        retries=1,
    )
    for invalid in (True, -1, 0.5, float("inf")):
        with pytest.raises(ValueError):
            tracker.record_usage("qa", defects=invalid)
    path = tracker.save(tmp_path)
    data = json.loads(path.read_text())
    assert data["total_input_tokens"] is None
    assert data["total_estimated_cost_usd"] is None
    rows = data["lifecycle"]
    assert rows == tracker.load(tmp_path).lifecycle()
    assert rows["actual_cost_usd"] == {"value": 0, "observed_phases": 1, "phases": 2}
    assert rows["wait_seconds"]["value"] is None
    assert rows["test_seconds"]["value"] == 2.5


@pytest.mark.asyncio
async def test_engine_per_run_authority_and_measured_usage(tmp_path):
    prepare_work_item(tmp_path)
    calls = []
    engine = WorkflowEngine(tmp_path)
    context = WorkflowContext(
        tmp_path, engine.config_manager, metadata={"authorized_actions": ["additional_cost"]}
    )

    async def handler(ctx):
        calls.append(ctx.metadata["execution_guidance"])
        return PhaseResult(
            Phase.DISCOVERY,
            True,
            1,
            quality_score=100,
            usage={
                "model": "sonnet",
                "input_tokens": 10,
                "output_tokens": 5,
                "human_interventions": 2,
                "wait_seconds": 3,
                "rework_count": 1,
            },
        )

    engine.register_phase_handler(
        Phase.DISCOVERY, handler, required_actions=frozenset({"additional_cost"})
    )
    with pytest.raises(PermissionError):
        await engine.run([Phase.DISCOVERY], context)
    assert not calls
    await engine.run(
        [Phase.DISCOVERY],
        context,
        authorized_actions=frozenset({(Phase.DISCOVERY, "additional_cost")}),
    )
    assert calls == [stage_guidance("research")]
    rows = PipelineCostTracker().load(tmp_path).lifecycle()
    assert rows["input_tokens"]["value"] == 10
    assert rows["estimated_cost_usd"]["value"] > 0
    assert rows["human_interventions"]["value"] == 2
    with pytest.raises(PermissionError):
        await engine.run([Phase.DISCOVERY], context)


def test_marking_complete_never_expands_scope(tmp_path, monkeypatch):
    from fundev.creators.task_executor import SpecTaskExecutor
    from fundev.deployers.delivery import DeliveryPackager

    path = tasks_at(tmp_path)
    path.write_text(path.read_text(encoding="utf-8").replace("[ ]", "[x]", 1), encoding="utf-8")
    executor = SpecTaskExecutor(tmp_path, "current")
    monkeypatch.setattr(
        executor, "_execute_task", lambda *_: pytest.fail("expanded without evidence")
    )
    summary = executor.execute("current", {"frontend": "none", "backend": "python"})
    assert {"1.1", "1.2"} <= set(summary.failed_tasks)
    assert "未通过验收" in str(DeliveryPackager(tmp_path, "current").package())
    assert executor._run_command(["nonexistent-fundev-test-executable"], timeout=2) is False


def test_rebound_docs_require_new_verification(tmp_path):
    from fundev.workflow_guard import save_bound_docs_confirmation

    tasks_at(tmp_path)
    verify(tmp_path)
    (tmp_path / "output/current-prd.md").write_text("new goal")
    save_bound_docs_confirmation(tmp_path, {"status": "confirmed", "actor": "user"})
    assert not inspect_active_tasks(tmp_path).verified


@pytest.mark.parametrize("mode", ["standard", "jam"])
def test_dsh_evidence_keeps_existing_binding(tmp_path, mode):
    from tests.unit.test_dsh_spec_documents import call, prepare

    item = prepare(tmp_path, mode)
    call(tmp_path, "spec", mode, item=item)
    (tmp_path / "core.py").write_text("def save(): return 1")
    xml(tmp_path)
    verify_task(
        tmp_path, item, "1.1", report="result.xml", sources=["core.py"], cases=["test_save"]
    )
    assert inspect_active_tasks(tmp_path).verified == {"1.1"}
    response = call(tmp_path, "instructions", mode, item=item)
    assert response["spec_ready"] and "下一项未完成任务：1.2" in response["instructions"]
    (tmp_path / "core.py").write_text("changed")
    assert "不能开始依赖任务" in call(tmp_path, "instructions", mode, item=item)["instructions"]


def test_session_commands_are_local_and_do_not_approve(tmp_path, monkeypatch):
    from fundev.cli import FundevCLI

    tasks_at(tmp_path)
    monkeypatch.chdir(tmp_path)
    cli = FundevCLI()
    store = StateStore(tmp_path)
    before = store.workflow_path.read_bytes()
    assert cli.run(["session", "pin-objective", "保留目标", "--constraint", "不发布"]) == 0
    assert cli.run(["session", "handoff", "--trigger", "blocker", "--next", "重跑测试"]) == 0
    assert store.workflow_path.read_bytes() == before
    brief = store.session_brief_path.read_text(encoding="utf-8")
    assert "不发布" in brief and "保留目标" in brief
    assert "重跑测试" in build_compact_reorient_card(tmp_path)


def test_missing_dependencies_and_cycles_do_not_pass(tmp_path):
    tasks_at(tmp_path)
    tasks = ChangeManager(tmp_path).load_change("current").tasks
    tasks[0].dependencies = ["absent"]
    assert "缺失" in review_tasks(tmp_path, "current", tasks).issues["1.1"]
    tasks[0].dependencies = ["1.2"]
    assert all(
        "循环" in reason for reason in review_tasks(tmp_path, "current", tasks).issues.values()
    )


def test_mismatched_totals_and_erased_conditions(tmp_path):
    path = tasks_at(tmp_path)
    verify(tmp_path)
    data = (tmp_path / "result.xml").read_text()
    (tmp_path / "result.xml").write_text('<testsuites failures="1">' + data + "</testsuites>")
    with pytest.raises(ValueError, match="汇总"):
        verify(tmp_path)
    path.write_text("# Tasks\n- [x] **1.1: no criteria**\n")
    assert "1.1" in inspect_active_tasks(tmp_path).issues
    path.unlink()
    assert inspect_active_tasks(tmp_path).issues


def test_failed_dsh_binding_does_not_write_receipt(tmp_path):
    from tests.unit.test_dsh_spec_documents import call, prepare

    item = prepare(tmp_path)
    call(tmp_path, "spec", item=item)
    path = tmp_path / ".fundev" / "changes" / item / "tasks.md"
    path.write_bytes(path.read_bytes() + b"\nchanged\n")
    (tmp_path / "core.py").write_text("def save(): return 1")
    xml(tmp_path)
    with pytest.raises(ValueError, match="独立编辑"):
        verify_task(
            tmp_path, item, "1.1", report="result.xml", sources=["core.py"], cases=["test_save"]
        )
    assert not (tmp_path / ".fundev/evidence/tasks").exists()
