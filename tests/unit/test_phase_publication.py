"""Fault injection across output, checkpoint and authoritative state commits."""

import asyncio
import io
import json
from unittest.mock import Mock
from zipfile import ZipFile

import pytest

from fundev import state_store
from fundev.deployers.delivery import DeliveryPackager
from fundev.orchestrator.engine import Phase, WorkflowEngine
from fundev.orchestrator.publication import PhasePublication
from fundev.state_store import (
    StateConflictError,
    StateLockTimeoutError,
    StateStore,
    StateStoreError,
)


@pytest.fixture
def prepared(tmp_path):
    batch = PhasePublication(tmp_path)
    store = StateStore(tmp_path)
    store.commit_workflow({"engine_progress": {"pending_publication_id": batch.key}})
    path = tmp_path / "output/report.md"
    path.parent.mkdir(exist_ok=True)
    path.write_bytes(b"before")
    batch.stage(path, "after")
    batch.stage(tmp_path / ".fundev/checkpoints/discovery.json", "{}")
    return batch, path


def test_partial_publication_is_reversible_after_restart(tmp_path, prepared):
    batch, path = prepared

    def interrupt():
        if path.read_bytes() == b"after":
            raise InterruptedError

    batch.check = interrupt
    with pytest.raises(InterruptedError):
        batch.publish()
    assert batch.journal.exists()
    PhasePublication.recover(tmp_path)
    PhasePublication.recover(tmp_path)
    assert path.read_bytes() == b"before"
    assert not batch.journal.exists()


@pytest.mark.parametrize("committed", [True, False])
def test_state_decides_recovery_after_last_file(tmp_path, prepared, committed):
    batch, path = prepared
    batch.publish()
    if committed:
        StateStore(tmp_path).commit_workflow(
            {"engine_progress": {"publication_id": batch.key}}, expected_revision=1
        )
    PhasePublication.recover(tmp_path)
    assert path.read_bytes() == (b"after" if committed else b"before")
    assert (tmp_path / ".fundev/checkpoints/discovery.json").exists() == committed
    assert not batch.journal.exists()


def test_preserve_edit_during_or_after_generation(tmp_path, prepared):
    batch, path = prepared
    path.write_bytes(b"user")
    with pytest.raises(StateConflictError):
        batch.publish()
    assert path.read_bytes() == b"user"
    path.write_bytes(b"before")
    batch.publish()
    path.write_bytes(b"another edit")
    with pytest.raises(StateConflictError):
        PhasePublication.recover(tmp_path)
    assert path.read_bytes() == b"another edit" and batch.journal.exists()


def test_recovery_refuses_unrelated_sources(tmp_path, prepared):
    batch, _ = prepared
    batch.publish()
    source = tmp_path / "unrelated.py"
    source.write_bytes(b"after")
    record = json.loads(batch.journal.read_bytes())
    record["files"][0]["path"] = source.name
    batch.journal.write_text(json.dumps(record), encoding="utf8")
    with pytest.raises(StateConflictError):
        PhasePublication.recover(tmp_path)
    assert source.read_bytes() == b"after"


def test_archive_sees_candidates_without_publishing(tmp_path):
    batch = PhasePublication(tmp_path)
    batch.stage(tmp_path / "Dockerfile", b"FROM scratch")
    archive = io.BytesIO()
    DeliveryPackager(tmp_path, "demo")._build_archive(archive, ["Dockerfile"], [], batch.contents)
    with ZipFile(archive) as z:
        assert z.read("Dockerfile") == b"FROM scratch"
    assert not (tmp_path / "Dockerfile").exists()


@pytest.fixture
def runtime(tmp_path, monkeypatch):
    webhook = Mock()
    monkeypatch.setattr("fundev.webhooks.send_webhook", webhook)
    engine = WorkflowEngine(tmp_path)
    engine.console = None
    engine.knowledge_pusher = None
    monkeypatch.setattr(engine, "_calculate_quality_score", lambda *a: 95.0)
    completed = Mock()
    monkeypatch.setattr(engine, "_notify_phase_finished", completed)
    return engine, completed, webhook


def test_revision_race_rejects_stale_output(tmp_path, runtime):
    engine, completed, _ = runtime
    store = StateStore(tmp_path)
    path = tmp_path / "output/stale.md"

    def race(ctx):
        engine._stage_text(path, "stale")
        store.commit_workflow({**store.load_workflow(), "owner": "next"})

    engine.register_phase_handler(Phase.DISCOVERY, race)
    with pytest.raises(StateConflictError):
        asyncio.run(engine.run([Phase.DISCOVERY]))
    assert store.load_workflow()["owner"] == "next"
    assert not path.exists() and not engine._load_checkpoint(Phase.DISCOVERY)
    completed.assert_not_called()


def test_failed_authoritative_write_cannot_emit_success(tmp_path, runtime, monkeypatch):
    engine, completed, webhook = runtime
    store = StateStore(tmp_path)
    path = tmp_path / "output/file.md"
    engine.register_phase_handler(
        Phase.DISCOVERY, lambda ctx: engine._stage_text(path, "candidate")
    )
    original = state_store.atomic_write_text

    def fail(target, text):
        if (
            target == store.workflow_path
            and "publication_id" in json.loads(text)["engine_progress"]
        ):
            raise OSError("disk full")
        return original(target, text)

    monkeypatch.setattr(state_store, "atomic_write_text", fail)
    with pytest.raises(StateStoreError, match="disk full"):
        asyncio.run(engine.run([Phase.DISCOVERY]))
    assert not path.exists() and not engine._load_checkpoint(Phase.DISCOVERY)
    assert not (tmp_path / ".fundev/checkpoints/sessions/latest.json").exists()
    assert json.loads(store.latest_path.read_bytes()) == store.load_workflow()
    completed.assert_not_called()
    webhook.assert_not_called()


def test_resume_skips_committed_work_and_notifications(tmp_path, runtime):
    engine, completed, webhook = runtime
    handler = Mock(return_value={})
    engine.register_phase_handler(Phase.DISCOVERY, handler)
    webhook.side_effect = OSError("unavailable")
    for resume in (False, True):
        assert asyncio.run(engine.run([Phase.DISCOVERY], resume=resume))[Phase.DISCOVERY].success
    handler.assert_called_once()
    completed.assert_called_once()
    webhook.assert_called_once()


def test_competing_engine_is_rejected_before_dispatch(tmp_path, runtime):
    engine, completed, _ = runtime
    with StateStore(tmp_path).execution_lock(), pytest.raises(StateLockTimeoutError):
        asyncio.run(engine.run([Phase.DISCOVERY]))
    completed.assert_not_called()


@pytest.mark.parametrize(
    "name",
    [
        "output/../output/report.md",
        "../output/report.md",
        ".git/config",
        ".fundev/workflow-state.json",
    ],
)
def test_normalization_cannot_authorize_other_targets(tmp_path, name):
    with pytest.raises(StateConflictError):
        PhasePublication(tmp_path).stage(tmp_path / name, "unsafe")


def test_history_weight_uses_worker_connection_and_closes_it(tmp_path, monkeypatch):
    from fundev.knowledge_evolution import KnowledgeStatsDB
    from fundev.orchestrator.knowledge_pusher import KnowledgeFileInfo, KnowledgePusher

    db = KnowledgeStatsDB(tmp_path / ".fundev/knowledge-stats.db")
    try:
        for i in range(3):
            db.record_usage("boost.md", "docs", str(i))
        conn = db._get_conn()
        assert conn is not None
        conn.execute("UPDATE knowledge_stats SET effectiveness_score=1.0")
        conn.commit()
    finally:
        db.close()
    pusher = KnowledgePusher(knowledge_dir=tmp_path / "knowledge")
    candidates = [
        KnowledgeFileInfo(n, n, "demo", "01-standards", "Doc") for n in ("plain.md", "boost.md")
    ]
    closed = []
    close = KnowledgeStatsDB.close

    def track(instance):
        close(instance)
        closed.append(instance)

    monkeypatch.setattr(KnowledgeStatsDB, "close", track)
    ranked = asyncio.run(asyncio.to_thread(pusher._rank_by_relevance, candidates, "", ""))
    assert ranked[0].path == "boost.md"
    assert len(closed) == 1 and closed[0]._conn is None
