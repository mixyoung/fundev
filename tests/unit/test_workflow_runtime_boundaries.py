"""Exercise ownership boundaries without any external services."""

import asyncio
import sys
from pathlib import Path
from unittest.mock import Mock

import pytest

from fundev.cli import FundevCLI
from fundev.hooks.manager import HookManager
from fundev.hooks.models import HookDefinition
from fundev.orchestrator.engine import Phase, WorkflowEngine
from fundev.orchestrator.phase_runtime import WorkflowStoppedError, blocking, execute_phase
from fundev.orchestrator.plan_executor import PlanExecutor
from fundev.orchestrator.publication import PhasePublication
from fundev.state_store import StateConflictError, StateStore
from fundev.web import api


def test_disk_cancellation_beats_stale_worker_and_is_scoped(tmp_path, monkeypatch):
    monkeypatch.setattr(api, "_RUN_STORE", {})
    run_id = "worker1"
    stale = api._store_run_state(run_id, tmp_path, status="running", project_dir=str(tmp_path))
    api._store_run_state(run_id, tmp_path, status="cancelling", cancel_requested=True)
    api._RUN_STORE[run_id] = stale
    assert api._is_cancel_requested(run_id, tmp_path)
    assert api._get_run_state(run_id, tmp_path / "other") is None
    api._RUN_STORE.clear()
    assert api._store_run_state(run_id, tmp_path, status="running")["status"] == "cancelling"
    assert api._store_run_state(run_id, tmp_path, status="cancelled", cancel_requested=False)[
        "cancel_requested"
    ]
    assert api._store_run_state(run_id, tmp_path, status="completed")["status"] == "cancelled"


def test_start_and_cancel_are_serialized(tmp_path, monkeypatch):
    monkeypatch.setattr(api, "_RUN_STORE", {})
    api._store_run_state("q", tmp_path, status="queued")
    assert (
        api._store_run_state("q", tmp_path, status="cancelling", cancel_requested=True)["status"]
        == "cancelled"
    )
    assert api._store_run_state("q", tmp_path, status="running")["status"] == "cancelled"
    api._store_run_state("done", tmp_path, status="completed")
    assert (
        api._store_run_state("done", tmp_path, status="cancelling", cancel_requested=True)["status"]
        == "completed"
    )


def test_cli_and_engine_share_exclusive_writer(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    cli = FundevCLI()
    entry = Mock(return_value=0)
    monkeypatch.setattr(cli, "_run_owned_pipeline", entry)
    with StateStore(tmp_path).execution_lock():
        assert cli._cmd_pipeline(None) == 1
    entry.assert_not_called()
    assert cli._cmd_pipeline(None) == 0


def test_cli_interrupt_records_resumable_failure_stage(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    monkeypatch.setenv("FUNDEV_DISABLE_WEB", "1")
    cli = FundevCLI()
    monkeypatch.setattr(cli, "_ensure_pipeline_host_ready", lambda **kwargs: True)
    write = cli._write_pipeline_run_state

    def interrupt(project, payload):
        if payload["status"] == "running":
            raise KeyboardInterrupt
        write(project, payload)

    monkeypatch.setattr(cli, "_write_pipeline_run_state", interrupt)
    assert cli.run(["pipeline", "构建一个支持登录和看板的平台"]) == 130
    assert cli._read_pipeline_run_state(tmp_path)["status"] == "cancelled"
    with StateStore(tmp_path).execution_lock():
        assert not list((tmp_path / "output").glob("*-prd.md"))


def test_cli_documents_remain_bound_to_revision(tmp_path):
    store = StateStore(tmp_path)
    batch = PhasePublication(tmp_path)
    path = tmp_path / "output/demo-prd.md"
    batch.stage(path, "doc")
    store.commit_workflow({"current_stage": "research"})
    with pytest.raises(StateConflictError):
        batch.commit_cli_documents(0)
    assert not path.exists()
    batch.commit_cli_documents(1)
    assert path.read_bytes() == b"doc"
    assert store.load_workflow()["current_stage"] == "research"
    assert not batch.journal.exists()


def test_pre_phase_veto_blocks_handler(tmp_path, monkeypatch):
    engine = WorkflowEngine(tmp_path)
    engine.console = None
    engine.hook_manager = Mock()
    engine.hook_manager.has_blocking_result.return_value = True
    handler = Mock()
    engine.register_phase_handler(Phase.DISCOVERY, handler)
    monkeypatch.setattr("fundev.webhooks.send_webhook", Mock())
    assert not asyncio.run(engine.run([Phase.DISCOVERY]))[Phase.DISCOVERY].success
    handler.assert_not_called()


@pytest.mark.parametrize("hook", [True, False])
def test_stop_terminates_owned_process_before_late_write(tmp_path: Path, hook):
    ready = tmp_path / "ready"
    late = tmp_path / "late"
    script = "from pathlib import Path;import time;Path('ready').touch();time.sleep(3);Path('late').touch()"

    def invoke():
        if hook:
            definition = HookDefinition(executable=sys.executable, args=("-c", script), timeout=15)
            return HookManager(project_dir=tmp_path)._execute_command_hook(
                definition, "PrePhase", {}
            )
        return PlanExecutor(tmp_path)._run_command([sys.executable, "-c", script], tmp_path, 15)

    with pytest.raises(WorkflowStoppedError):
        asyncio.run(execute_phase("test", lambda: blocking(invoke), 10, ready.exists))
    assert ready.exists() and not late.exists()
