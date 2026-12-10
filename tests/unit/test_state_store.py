from __future__ import annotations

import json
from pathlib import Path

import pytest

from fundev.state_store import (
    PipelineStateMigrationError,
    StateConflictError,
    StateStore,
    StateStoreError,
)
from fundev.workflow_contract import RetiredFlowVariantError


def test_invalid_flow_cannot_be_written_even_as_a_new_state(tmp_path: Path) -> None:
    store = StateStore(tmp_path)
    with pytest.raises(RetiredFlowVariantError, match="不支持的 flow_variant 值"):
        store.commit_workflow({"flow_variant": "unknown-variant"})
    assert not store.state_dir.exists()


def test_invalid_primary_state_cannot_be_replaced_by_standard_commit(tmp_path: Path) -> None:
    store = StateStore(tmp_path)
    store.state_dir.mkdir()
    old = b'{"flow_variant":"unknown-variant","revision":1}'
    store.workflow_path.write_bytes(old)

    with pytest.raises(RetiredFlowVariantError, match="flow_variant"):
        store.commit_workflow({"flow_variant": "standard"}, expected_revision=1)

    assert store.workflow_path.read_bytes() == old
    assert not store.history_dir.exists()
    assert not store.event_path.exists()


def test_invalid_flow_in_a_recovery_snapshot_is_rejected_at_its_source(tmp_path: Path) -> None:
    store = StateStore(tmp_path)
    store.history_dir.mkdir(parents=True)
    old = b'{"flow_variant":"unknown-variant","revision":1}'
    store.latest_path.write_bytes(old)
    for recover in (
        store.load_workflow,
        lambda: store.apply_recovery({"path": str(store.latest_path)}),
    ):
        with pytest.raises(RetiredFlowVariantError) as caught:
            recover()
        assert caught.value.source == ".fundev/workflow-history/latest.json"
    assert not store.workflow_path.exists()
    assert store.latest_path.read_bytes() == old


def test_state_store_commits_revision_history_and_event(tmp_path: Path) -> None:
    store = StateStore(tmp_path)

    first = store.commit_workflow(
        {
            "work_item_id": "state-test",
            "artifact_prefix": "state-test",
            "binding_status": "pre_spec",
            "active_change_id": "",
            "status": "research",
        }
    )
    second = store.commit_workflow(
        {**first.payload, "status": "docs"},
        expected_revision=first.revision,
    )

    assert first.revision == 1
    assert second.revision == 2
    assert store.load_workflow()["revision"] == 2
    assert (tmp_path / ".fundev" / "workflow-history" / "latest.json").is_file()
    brief = (tmp_path / ".fundev" / "SESSION_BRIEF.md").read_text(encoding="utf-8")
    assert "来源工作项: state-test" in brief
    assert "状态修订: 2" in brief
    assert store.session_brief_health()["current"] is True
    events = (tmp_path / ".fundev" / "workflow-events.jsonl").read_text(encoding="utf-8")
    assert '"revision": 2' in events


def test_state_store_rejects_stale_expected_revision(tmp_path: Path) -> None:
    store = StateStore(tmp_path)
    current = store.commit_workflow({"status": "research"})
    store.commit_workflow({**current.payload, "status": "docs"})

    with pytest.raises(StateConflictError, match="expected revision 1"):
        store.commit_workflow(
            {**current.payload, "status": "quality"},
            expected_revision=1,
        )

    assert store.load_workflow()["status"] == "docs"


def test_state_store_migrates_and_removes_legacy_pipeline_state(tmp_path: Path) -> None:
    fundev = tmp_path / ".fundev"
    fundev.mkdir()
    legacy = fundev / "pipeline-state.json"
    legacy.write_text(
        json.dumps(
            {
                "current_phase": "qa",
                "canonical_phase": "quality",
                "phase_index": 5,
                "total_phases": 7,
                "phases_completed": ["discovery", "intelligence", "drafting", "redteam"],
                "phases_remaining": ["qa", "delivery", "deployment"],
                "canonical_phases_completed": ["research", "docs", "quality"],
                "canonical_phases_remaining": ["quality", "delivery"],
                "active_experts": ["QA", "SECURITY"],
            }
        ),
        encoding="utf-8",
    )

    result = StateStore(tmp_path).commit_workflow(
        {
            "work_item_id": "migration-test",
            "artifact_prefix": "migration-test",
            "binding_status": "pre_spec",
            "active_change_id": "",
            "status": "quality",
            "current_stage": "quality",
        }
    )

    assert not legacy.exists()
    assert result.payload["engine_progress"]["current_phase"] == "qa"
    receipts = list((fundev / "workflow-history").glob("pipeline-state-migration-*.json"))
    assert len(receipts) == 1
    receipt = json.loads(receipts[0].read_text(encoding="utf-8"))
    assert receipt["status"] == "migrated"
    assert receipt["source_sha256"]


def test_state_store_does_not_delete_invalid_pipeline_state(tmp_path: Path) -> None:
    fundev = tmp_path / ".fundev"
    fundev.mkdir()
    legacy = fundev / "pipeline-state.json"
    legacy.write_text("{broken", encoding="utf-8")

    with pytest.raises(PipelineStateMigrationError):
        StateStore(tmp_path).commit_workflow({"status": "research"})

    assert legacy.exists()
    assert not (fundev / "workflow-state.json").exists()


def test_state_store_falls_back_to_latest_snapshot_for_read(tmp_path: Path) -> None:
    store = StateStore(tmp_path)
    committed = store.commit_workflow({"status": "docs_confirm"})
    (tmp_path / ".fundev" / "workflow-state.json").write_text("{broken", encoding="utf-8")

    recovered = store.load_workflow()

    assert recovered["status"] == "docs_confirm"
    assert recovered["revision"] == committed.revision


def test_session_brief_health_repairs_stale_summary(tmp_path: Path) -> None:
    store = StateStore(tmp_path)
    committed = store.commit_workflow({"work_item_id": "repair-test", "status": "research"})
    store.session_brief_path.write_text(
        "# Fundev Session Brief\n\n- 来源工作项: old\n- 状态修订: 0\n",
        encoding="utf-8",
    )

    health = store.session_brief_health(repair=True)

    assert health["status"] == "repaired"
    assert health["current"] is True
    brief = store.session_brief_path.read_text(encoding="utf-8")
    assert "来源工作项: repair-test" in brief
    assert f"状态修订: {committed.revision}" in brief


def test_state_store_requires_revision_cas_when_state_exists(tmp_path: Path) -> None:
    store = StateStore(tmp_path)
    store.commit_workflow({"work_item_id": "strict-test", "status": "research"})

    with pytest.raises(StateConflictError, match="stale-write protection"):
        store.commit_workflow({"status": "docs"})

    # 授权的整体重置必须显式声明
    reset = store.commit_workflow(
        {"work_item_id": "strict-test", "status": "research"},
        allow_unconditional=True,
    )
    assert reset.revision == 2


def test_state_store_blocks_commit_on_corrupt_current_and_recovers(tmp_path: Path) -> None:
    store = StateStore(tmp_path)
    first = store.commit_workflow({"work_item_id": "corrupt-test", "status": "research"})
    store.workflow_path.write_text("{corrupted", encoding="utf-8")

    with pytest.raises(StateStoreError, match="损坏"):
        store.commit_workflow({"status": "docs"}, expected_revision=first.revision)

    health = store.workflow_health()
    assert health["status"] == "corrupt"
    assert health["candidates"]
    assert health["candidates"][0]["revision"] == first.revision

    candidate = store.prepare_recovery()
    assert candidate is not None
    assert candidate["revision"] == first.revision

    recovered = store.apply_recovery(candidate)
    assert recovered["revision"] == first.revision
    assert store.load_workflow()["status"] == "research"
    events = (tmp_path / ".fundev" / "workflow-events.jsonl").read_text(encoding="utf-8")
    assert "state_recovered" in events

    # 恢复后恢复正常提交协议
    second = store.commit_workflow(
        {**store.load_workflow(), "status": "docs"},
        expected_revision=first.revision,
    )
    assert second.revision == first.revision + 1
