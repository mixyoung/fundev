"""Exercise the real dispatcher without external services or workflow side effects."""

from __future__ import annotations

import asyncio
import inspect
import threading
import warnings
from functools import partial
from pathlib import Path
from unittest.mock import AsyncMock

import pytest

from fundev.exceptions import PhaseExecutionError
from fundev.orchestrator import engine as engine_module
from fundev.orchestrator.engine import Phase, PhaseResult, WorkflowContext, WorkflowEngine
from tests.support.workflow_reliability import prepare_work_item


def _make_engine(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> WorkflowEngine:
    monkeypatch.setattr("fundev.webhooks.send_webhook", lambda *args, **kwargs: None)
    instance = WorkflowEngine(tmp_path)
    instance.console = None
    instance.knowledge_pusher = None
    monkeypatch.setattr(instance, "_calculate_quality_score", lambda *args: 95.0)
    return instance


@pytest.fixture
def engine(tmp_path, monkeypatch):
    return _make_engine(tmp_path, monkeypatch)


def test_sync_runs_off_loop_once_without_deprecated_api(engine, workflow_context, monkeypatch):
    # Model the removal without changing asyncio internals used by the event loop.
    class LoopAPI:
        get_running_loop = staticmethod(asyncio.get_running_loop)

    monkeypatch.setattr(engine_module, "asyncio", LoopAPI)
    calls = []

    def sync(context):
        calls.append(context)
        return threading.get_ident()

    thread = asyncio.run(engine._execute_handler_async(sync, workflow_context))
    assert thread != threading.get_ident()
    assert calls == [workflow_context]


def test_deprecated_dispatch_api_is_an_error_in_fundev():
    with pytest.raises(DeprecationWarning, match="iscoroutinefunction"):
        warnings.warn_explicit(
            "'asyncio.iscoroutinefunction' is deprecated",
            DeprecationWarning,
            filename=engine_module.__file__,
            lineno=1,
            module=engine_module.__name__,
        )


@pytest.mark.parametrize("kind", ["function", "bound", "partial", "callable", "wrapper", "mock"])
def test_coroutines_finish_once_on_owning_loop(engine, workflow_context, kind):
    async def exercise():
        loop = asyncio.get_running_loop()
        calls = []

        async def work(context):
            assert asyncio.get_running_loop() is loop
            await asyncio.sleep(0)
            calls.append(context)
            return "done"

        class Processor:
            async def __call__(self, context):
                return await work(context)

        processor = Processor()
        handlers = {
            "function": work,
            "bound": processor.__call__,
            "partial": partial(work),
            "callable": processor,
            "wrapper": lambda context: work(context),
            "mock": AsyncMock(side_effect=work),
        }
        output = await engine._execute_handler_async(handlers[kind], workflow_context)
        assert output == "done"
        assert calls == [workflow_context]

    asyncio.run(exercise())


def test_sync_factory_can_return_a_loop_owned_future(engine, workflow_context):
    async def exercise():
        future = asyncio.get_running_loop().create_future()
        future.set_result("ready")
        assert await engine._execute_handler(lambda ctx: future, workflow_context) == "ready"

    asyncio.run(exercise())


def test_async_handler_returning_a_pending_task_is_resolved(engine, workflow_context):
    async def schedule(context):
        return asyncio.create_task(asyncio.sleep(0, result="complete"))

    assert asyncio.run(engine._execute_handler_async(schedule, workflow_context)) == "complete"


@pytest.mark.parametrize("kind", ["sync", "async", "wrapper"])
def test_phase_reports_handler_failure_once(engine, workflow_context, kind):
    calls = []

    def fail(context):
        calls.append(context)
        raise LookupError("dispatch failure")

    async def fail_async(context):
        await asyncio.sleep(0)
        fail(context)

    handlers = {"sync": fail, "async": fail_async, "wrapper": lambda ctx: fail_async(ctx)}
    engine.register_phase_handler(Phase.DISCOVERY, handlers[kind])
    with pytest.raises(PhaseExecutionError, match="dispatch failure") as error:
        asyncio.run(engine._run_phase(Phase.DISCOVERY, workflow_context))
    assert isinstance(error.value.__cause__, LookupError)
    assert calls == [workflow_context]


@pytest.mark.parametrize("wrapped", [False, True])
def test_phase_deadline_includes_returned_awaitable(engine, workflow_context, wrapped):
    cancelled = asyncio.Event()

    async def wait(context):
        try:
            await asyncio.Event().wait()
        finally:
            cancelled.set()

    engine.register_phase_handler(Phase.DISCOVERY, (lambda ctx: wait(ctx)) if wrapped else wait)
    with pytest.raises(PhaseExecutionError, match="超时"):
        asyncio.run(engine._run_phase(Phase.DISCOVERY, workflow_context, phase_timeout=1))
    assert cancelled.is_set()


def test_caller_cancellation_reaches_returned_coroutine(engine, workflow_context):
    async def exercise():
        started = asyncio.Event()
        cancelled = asyncio.Event()

        async def wait(context):
            started.set()
            try:
                await asyncio.Event().wait()
            finally:
                cancelled.set()

        task = asyncio.create_task(
            engine._execute_handler_async(lambda ctx: wait(ctx), workflow_context)
        )
        try:
            await asyncio.wait_for(started.wait(), timeout=5)
        finally:
            task.cancel()
        with pytest.raises(asyncio.CancelledError):
            await task
        assert cancelled.is_set()

    asyncio.run(exercise())


def test_phase_preserves_explicit_result_from_wrapper(engine, workflow_context):
    expected = PhaseResult(Phase.DISCOVERY, success=False, duration=1, quality_score=42)

    async def reject(context: WorkflowContext):
        return expected

    engine.register_phase_handler(Phase.DISCOVERY, lambda ctx: reject(ctx))
    actual = asyncio.run(engine._run_phase(Phase.DISCOVERY, workflow_context))
    assert actual is expected
    assert not actual.success and actual.quality_score == 42
    assert not inspect.isawaitable(actual.output)


@pytest.mark.parametrize("accept", [False, True])
def test_wrapped_handler_must_finish_before_acceptance_or_checkpoint(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    accept: bool,
) -> None:
    prepare_work_item(tmp_path)
    engine = _make_engine(tmp_path, monkeypatch)
    started = asyncio.Event()
    release = asyncio.Event()
    calls: list[str] = []
    notifications: list[bool] = []
    session = tmp_path / ".fundev/checkpoints/sessions/latest.json"

    async def review():
        started.set()
        await release.wait()
        return {"passed": accept, "blocking_reasons": [] if accept else ["blocked"]}

    def wrapper(context):
        calls.append("review")
        return review()

    def finished(phase, result, context):
        notifications.append(result.success)

    monkeypatch.setattr(engine, "_notify_phase_finished", finished)
    engine.register_phase_handler(Phase.REDTEAM, wrapper)

    async def exercise():
        task = asyncio.create_task(engine.run(phases=[Phase.REDTEAM]))
        try:
            await asyncio.wait_for(started.wait(), timeout=5)
            assert not task.done()
            assert notifications == []
            assert not session.exists()
            assert engine._load_checkpoint(Phase.REDTEAM) is None
        finally:
            release.set()
            results = await task
        return results

    results = asyncio.run(exercise())
    assert calls == ["review"]
    assert notifications == [accept]
    assert results[Phase.REDTEAM].success is accept
    assert (engine._load_checkpoint(Phase.REDTEAM) is not None) is accept
    assert session.exists() is accept


@pytest.mark.parametrize("threaded", [False, True])
def test_stop_during_phase_never_accepts_a_late_result(tmp_path, monkeypatch, threaded):
    from fundev.review_state import load_workflow_state

    engine = _make_engine(tmp_path, monkeypatch)
    started = threading.Event()
    stopped = threading.Event()

    def worker(context):
        started.set()
        assert context.cancel_event.wait(timeout=5)
        stopped.set()
        return "late"

    async def cooperative(context):
        started.set()
        try:
            await asyncio.Event().wait()
        except asyncio.CancelledError:
            stopped.set()
            return "late"

    engine.register_phase_handler(Phase.DISCOVERY, worker if threaded else cooperative)
    results = asyncio.run(
        engine.run(phases=[Phase.DISCOVERY, Phase.INTELLIGENCE], stop_requested=started.is_set)
    )
    assert stopped.is_set()
    assert not results[Phase.DISCOVERY].success
    assert Phase.INTELLIGENCE not in results
    assert engine._load_checkpoint(Phase.DISCOVERY) is None
    assert load_workflow_state(tmp_path)["pipeline_run_state"]["status"] == "cancelled"


def test_timeout_includes_knowledge_preparation(tmp_path, monkeypatch, workflow_context):
    from types import SimpleNamespace

    from fundev.orchestrator.phase_runtime import cancellation_signal

    engine = _make_engine(tmp_path, monkeypatch)
    calls = []

    def slow(**kwargs):
        calls.append("knowledge")
        assert cancellation_signal().wait(3)
        raise RuntimeError("stopped")

    engine.knowledge_pusher = SimpleNamespace(push_layered=lambda *a, **kwargs: slow())
    engine.register_phase_handler(Phase.DISCOVERY, lambda ctx: calls.append("handler"))
    with pytest.raises(PhaseExecutionError, match="超时"):
        asyncio.run(engine._run_phase(Phase.DISCOVERY, workflow_context, phase_timeout=1))
    assert calls == ["knowledge"]
