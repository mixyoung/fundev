from __future__ import annotations

from hashlib import sha256
from pathlib import Path

import pytest

from fundev.integrations.dsh_primary_bridge import apply_request
from fundev.review_state import (
    load_docs_confirmation,
    load_workflow_state,
    save_baseline_confirmation,
    save_workflow_state,
)
from fundev.skills.skill_template import SkillTemplate
from fundev.workflow_guard import WorkflowGateError
from tests.fixtures.frozen_skill_template import frozen_skill_template
from tests.support.jam_render_comparison import (
    ensure_jam_historical_imports,
    historical_jam_skill_name,
    jam_comparison_text,
)
from tests.support.skill_version_comparison import (
    intentional_copy_comparison,
    version_only_comparison,
)

ensure_jam_historical_imports()


@pytest.fixture
def project(tmp_path: Path) -> Path:
    (tmp_path / "fundev.yaml").write_text(
        "name: native-fixture\nplatform: cli\nfrontend: none\nbackend: python\n", encoding="utf-8"
    )
    return tmp_path


def call(project: Path, op: str, *, mode: str = "standard", **fields):
    return apply_request(
        {
            "project": str(project),
            "session": "native-test-session",
            "mode": mode,
            "op": op,
            **fields,
        }
    )


def snapshots(project: Path) -> dict[str, bytes]:
    root = project / ".fundev"
    return {p.relative_to(root).as_posix(): p.read_bytes() for p in root.rglob("*") if p.is_file()}


def docs(project: Path, item: str) -> None:
    output = project / "output"
    output.mkdir()
    for suffix in ("research", "prd", "architecture", "uiux"):
        body = (
            "# Native task list\n\n## 功能需求\n\n### Requirement: TASK-01\n系统必须保存新建任务。\n\n#### Scenario: 新建\n- GIVEN 清单为空\n- WHEN 用户新建任务\n- THEN 清单保存并显示该任务\n"
            if suffix == "prd"
            else f"# Native test {suffix}\n项目内保存任务，未知结果不算通过。\n"
        )
        (output / f"{item}-{suffix}.md").write_text(body, encoding="utf-8")


@pytest.mark.parametrize("mode", ["standard", "jam"])
def test_native_work_item_and_confirmed_spec_stay_bound(project, mode):
    started = call(project, "start", mode=mode)
    item = started["item"]
    assert started["policy"] == "draft"
    assert started["mode"] == mode and item.startswith("dsh-")
    assert "DSH 主开发插件契约" in started["instructions"]
    assert ".dsh/skills" not in started["instructions"]
    assert not (project / ".dsh").exists()
    state = load_workflow_state(project)
    assert state["dsh_primary_binding"]["session_id"] == "native-test-session"
    assert state["flow_variant"] == mode and state["work_item_id"] == item
    with pytest.raises(ValueError, match="未要求创建 Spec"):
        call(project, "spec", mode=mode, item=item)
    assert not (project / ".fundev" / "changes" / item).exists()

    docs(project, item)
    before = snapshots(project)
    waiting = call(project, "inspect", mode=mode, item=item)
    assert waiting["policy"] == "wait" and waiting["stage"] == "docs_confirm"
    assert waiting["docs_digest"]
    assert snapshots(project) == before
    with pytest.raises(WorkflowGateError, match="确认版本已变化"):
        call(project, "confirm-docs", mode=mode, item=item, digest="0" * 64)
    assert load_docs_confirmation(project) is None

    approved = call(project, "confirm-docs", mode=mode, item=item, digest=waiting["docs_digest"])
    assert approved["stage"] == "spec"
    assert not (project / ".fundev" / "changes" / item).exists()
    done = call(project, "spec", mode=mode, item=item)
    change = project / ".fundev" / "changes" / item
    assert (change / "proposal.md").is_file() and (change / "tasks.md").is_file()
    state = load_workflow_state(project)
    assert state["active_change_id"] == item and state["flow_variant"] == mode
    assert done["policy"] == "implement"
    assert state["dsh_primary_binding"]["session_id"] == "native-test-session"

    (project / "output" / f"{item}-prd.md").write_text(
        "# revised after approval\n", encoding="utf-8"
    )
    assert call(project, "inspect", mode=mode, item=item)["policy"] == "wait"


def test_historical_seeai_state_can_resume_through_the_jam_entry(project):
    started = call(project, "start", mode="jam")
    item = started["item"]
    state = load_workflow_state(project)
    save_workflow_state(project, {**state, "flow_variant": "seeai"})
    before = snapshots(project)

    observed = call(project, "inspect", mode="jam", item=item)

    assert observed["item"] == item
    assert load_workflow_state(project)["flow_variant"] == "seeai"
    assert snapshots(project) == before


def test_conflicting_project_owner_and_mode_do_not_replace_work(project):
    first = call(project, "start")
    before = snapshots(project)
    with pytest.raises(ValueError, match="不属于"):
        call(project, "start", mode="jam")
    with pytest.raises(ValueError, match="不属于"):
        apply_request(
            {
                "project": str(project),
                "session": "other-session",
                "mode": "standard",
                "op": "inspect",
            }
        )
    with pytest.raises(ValueError, match="不属于"):
        call(project, "inspect", item="dsh-" + "0" * 20)
    assert snapshots(project) == before
    assert call(project, "start")["item"] == first["item"]
    assert snapshots(project) == before


def test_status_no_task_is_read_only(project):
    with pytest.raises(ValueError, match="没有已绑定"):
        call(project, "inspect")
    assert not (project / ".fundev").exists()


@pytest.mark.parametrize("mode", ["standard", "jam"])
def test_existing_projects_require_the_current_bound_baseline(project, mode):
    (project / "backend").mkdir()
    output = project / "output"
    output.mkdir()
    (output / "other-baseline-audit.md").write_text("# unrelated", encoding="utf-8")
    save_baseline_confirmation(project, {"status": "confirmed", "work_item_id": "other"})
    first = call(project, "start", mode=mode)
    item = first["item"]
    assert first["stage"] == "baseline" and first["policy"] == "draft"
    assert first["artifacts"] == [
        f"output/{item}-baseline-audit.md",
        f"output/{item}-baseline-audit.json",
    ]
    assert first["baseline_digest"] == ""
    audit = output / f"{item}-baseline-audit.md"
    audit.write_text("# owned current baseline", encoding="utf-8")
    waiting = call(project, "inspect", mode=mode, item=item)
    assert waiting["policy"] == "wait" and waiting["baseline_digest"]
    audit.write_text("# edited mid-review", encoding="utf-8")
    with pytest.raises(WorkflowGateError, match="确认版本已变化"):
        call(project, "confirm-baseline", mode=mode, item=item, digest=waiting["baseline_digest"])
    digest = call(project, "inspect", mode=mode, item=item)["baseline_digest"]
    opened = call(project, "confirm-baseline", mode=mode, item=item, digest=digest)
    assert opened["stage"] == "research" and opened["policy"] == "draft"
    assert opened["artifacts"] == [f"output/{item}-research.md"]
    audit.write_text("# third version", encoding="utf-8")
    assert call(project, "inspect", mode=mode, item=item)["policy"] == "wait"


def test_standard_frontend_requires_operator_evidence_and_bound_preview(project):
    from fundev.reviewers.ui_review_evidence import UIReviewEvidence
    from tests.support.ui_evidence_inputs import dump, publish_browser, synthetic_runtime_targets

    (project / "fundev.yaml").write_text(
        "name: native-fixture\nplatform: web\nfrontend: react\nbackend: python\n", encoding="utf-8"
    )
    item = call(project, "start")["item"]
    docs(project, item)
    dump(
        project / "output" / f"{item}-ui-contract.json",
        {
            "screen_recipes": [{"id": "home", "required_states": ["saved"]}],
            "verification_handoff": {"runtime_targets": synthetic_runtime_targets()},
        },
    )
    (project / "frontend").mkdir()
    (project / "frontend/index.html").write_text("<title>Native fixture</title>", encoding="utf-8")
    waiting = call(project, "inspect", item=item)
    call(project, "confirm-docs", item=item, digest=waiting["docs_digest"])
    frontend = call(project, "spec", item=item)
    assert frontend["stage"] == "frontend" and frontend["policy"] == "frontend"
    assert not frontend["preview_digest"] and frontend["artifacts"] == []
    with pytest.raises(ValueError, match="不在适用的预览确认门"):
        call(project, "confirm-preview", item=item, digest="0" * 64)
    proof = project / "output" / f"{item}-frontend-runtime.json"
    # A legacy boolean is not current runtime evidence. This remains a format
    # fixture; the synthetic bundle below is not an actual browser acceptance.
    proof.write_text('{"passed":true}', encoding="utf-8")
    assert call(project, "inspect", item=item)["stage"] == "frontend"
    publish_browser(UIReviewEvidence(project, item))
    ready = call(project, "inspect", item=item)
    assert ready["stage"] == "preview_confirm" and ready["policy"] == "wait"
    assert ready["preview_digest"]
    allowed = call(project, "confirm-preview", item=item, digest=ready["preview_digest"])
    assert allowed["stage"] == "backend" and allowed["policy"] == "implement"
    proof.write_text('{"passed":true,"revision":2}', encoding="utf-8")
    invalidated = call(project, "inspect", item=item)
    assert invalidated["stage"] == "frontend" and invalidated["policy"] == "frontend"
    assert not invalidated["preview_digest"]


def test_same_approved_spec_attempt_can_resume_without_overwriting(project, monkeypatch):
    import fundev.integrations.dsh_primary_bridge as bridge

    item = call(project, "start")["item"]
    docs(project, item)
    digest = call(project, "inspect", item=item)["docs_digest"]
    call(project, "confirm-docs", item=item, digest=digest)
    change = project / ".fundev" / "changes" / item
    original = bridge._write_spec_file

    def stop_after_proposal(path, data, previous):
        if path.name == "plan.md":
            assert (change / "proposal.md").is_file()
            raise OSError("owned simulated interruption")
        return original(path, data, previous)

    with monkeypatch.context() as scoped:
        scoped.setattr(bridge, "_write_spec_file", stop_after_proposal)
        with pytest.raises(OSError, match="owned simulated interruption"):
            call(project, "spec", item=item)
    proposal = (change / "proposal.md").read_bytes()
    assert not (change / "plan.md").exists()
    assert load_workflow_state(project)["active_change_id"] == ""
    assert bridge._write_spec_file is original
    assert call(project, "spec", item=item)["policy"] == "implement"
    assert (change / "proposal.md").read_bytes() == proposal
    assert (change / "plan.md").is_file()
    assert load_workflow_state(project)["active_change_id"] == item


def test_existing_spec_without_native_generation_receipt_is_not_adopted(project):
    item = call(project, "start")["item"]
    docs(project, item)
    call(
        project,
        "confirm-docs",
        item=item,
        digest=call(project, "inspect", item=item)["docs_digest"],
    )
    change = project / ".fundev" / "changes" / item
    change.mkdir(parents=True)
    (change / "proposal.md").write_text("# user-owned proposal", encoding="utf-8")
    before = snapshots(project)
    with pytest.raises(ValueError, match="不会自动覆盖或接管"):
        call(project, "spec", item=item)
    assert snapshots(project) == before


@pytest.mark.parametrize(
    ("host", "standard", "jam"),
    [
        (
            "claude-code",
            "288ee8c15e527b9acc3c5012387da2cfd7c27e3ad9b2189aa01ada81dd2d900b",
            "92dba112cf44e482262b1e38a4bbc46e79750dc114491cc9e2639bc65a700696",
        ),
        (
            "codex",
            "3a5aa563e4dd3771dbac601a2eedf876f314a8f442799192fa0e52f3c521bd9c",
            "059831378ccfd07853d781911012cb383d76ac4d19e406e3f5f7b887e0fd8cd7",
        ),
        (
            "codex-cli",
            "3a5aa563e4dd3771dbac601a2eedf876f314a8f442799192fa0e52f3c521bd9c",
            "059831378ccfd07853d781911012cb383d76ac4d19e406e3f5f7b887e0fd8cd7",
        ),
        (
            "deepseek-harness",
            "5d67bd0fbf4689f5829a859902bbb6f831e1c59879006a1e0235f1b689b6861c",
            "1e198e9005883c865c28d7305d645fdd0017452a5e891ed16394fbe95cda2494",
        ),
    ],
)
def test_existing_skill_templates_are_byte_stable(host, standard, jam):
    combined_standard = {
        "claude-code": "62cac3a026de37a36fc2c3d64fb108d786babaeb4ebc5e55b8dd0ffb5a7bd36d",
        "codex": "247e31e1be3148aa5abc7fc2186ea48915b64a523c69f16a9631983a61a800c1",
        "codex-cli": "247e31e1be3148aa5abc7fc2186ea48915b64a523c69f16a9631983a61a800c1",
        "deepseek-harness": "c43f97a997a660d3cdd4a5302a048f1616406c5128a6bbee29dfb922b750250c",
    }
    combined_jam = {
        "claude-code": "9f1c406ab731f96ca9e3b2a4a05203bbf9c0a1a09a65f68e8f2660423c9e5d99",
        "codex": "37f5aeba011683f8c895b038f5629d678434414725398b359e02c4ab0cf1da67",
        "codex-cli": "37f5aeba011683f8c895b038f5629d678434414725398b359e02c4ab0cf1da67",
        "deepseek-harness": "9926fe5ff460479ef8f95b535b48c62531db35d6185f1adac336b6f0653dfeb1",
    }
    for current_name, expected in (("fundev", standard), ("fundev-jam", jam)):
        historical_name = historical_jam_skill_name(current_name)
        historical_template = frozen_skill_template("3565e92").for_builtin(historical_name, host)
        historical = historical_template.render(host)
        assert sha256(historical.encode("utf-8")).hexdigest() == expected
        text = SkillTemplate.for_builtin(current_name, host).render(host)
        comparable = jam_comparison_text(
            version_only_comparison(
                intentional_copy_comparison(text), historical_template.frontmatter.version
            )
        )
        combined = combined_standard[host] if current_name == "fundev" else combined_jam[host]
        assert sha256(comparable.encode("utf-8")).hexdigest() == combined
        if host != "deepseek-harness":
            reference = (
                frozen_skill_template("56c9e46").for_builtin(historical_name, host).render(host)
            )
            assert comparable == jam_comparison_text(reference)
