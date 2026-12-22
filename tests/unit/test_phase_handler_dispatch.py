"""Exercise the real dispatcher without external services or workflow side effects."""

from __future__ import annotations

import asyncio
import inspect
import threading
import warnings
from functools import partial
from unittest.mock import AsyncMock

import pytest

from fundev.exceptions import PhaseExecutionError
from fundev.orchestrator import engine as engine_module
from fundev.orchestrator.engine import Phase, PhaseResult, WorkflowContext, WorkflowEngine

pytestmark = pytest.mark.asyncio


@pytest.fixture
def engine(tmp_path, monkeypatch):
    instance = WorkflowEngine(tmp_path)
    instance.knowledge_pusher = None
    monkeypatch.setattr(instance, "_calculate_quality_score", lambda *args: 95.0)
    return instance


async def test_sync_runs_off_loop_once_without_deprecated_api(
    engine, workflow_context, monkeypatch
):
    # Model the removal without changing asyncio internals used by the event loop.
    class LoopAPI:
        get_running_loop = staticmethod(asyncio.get_running_loop)

    monkeypatch.setattr(engine_module, "asyncio", LoopAPI)
    calls = []

    def sync(context):
        calls.append(context)
        return threading.get_ident()

    thread = await engine._execute_handler_async(sync, workflow_context)
    assert thread != threading.get_ident()
    assert calls == [workflow_context]


async def test_deprecated_dispatch_api_is_an_error_in_fundev():
    with pytest.raises(DeprecationWarning, match="iscoroutinefunction"):
        warnings.warn_explicit(
            "'asyncio.iscoroutinefunction' is deprecated",
            DeprecationWarning,
            filename=engine_module.__file__,
            lineno=1,
            module=engine_module.__name__,
        )


@pytest.mark.parametrize("kind", ["function", "bound", "partial", "callable", "wrapper", "mock"])
async def test_coroutines_finish_once_on_owning_loop(engine, workflow_context, kind):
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


async def test_sync_factory_can_return_a_loop_owned_future(engine, workflow_context):
    future = asyncio.get_running_loop().create_future()
    future.set_result("ready")
    assert await engine._execute_handler(lambda ctx: future, workflow_context) == "ready"


async def test_async_handler_returning_a_pending_task_is_resolved(engine, workflow_context):
    async def schedule(context):
        return asyncio.create_task(asyncio.sleep(0, result="complete"))

    assert await engine._execute_handler_async(schedule, workflow_context) == "complete"


@pytest.mark.parametrize("kind", ["sync", "async", "wrapper"])
async def test_phase_reports_handler_failure_once(engine, workflow_context, kind):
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
        await engine._run_phase(Phase.DISCOVERY, workflow_context)
    assert isinstance(error.value.__cause__, LookupError)
    assert calls == [workflow_context]


@pytest.mark.parametrize("wrapped", [False, True])
async def test_phase_deadline_includes_returned_awaitable(engine, workflow_context, wrapped):
    cancelled = asyncio.Event()

    async def wait(context):
        try:
            await asyncio.Event().wait()
        finally:
            cancelled.set()

    engine.register_phase_handler(Phase.DISCOVERY, (lambda ctx: wait(ctx)) if wrapped else wait)
    with pytest.raises(PhaseExecutionError, match="超时"):
        await engine._run_phase(Phase.DISCOVERY, workflow_context, phase_timeout=1)
    assert cancelled.is_set()


async def test_caller_cancellation_reaches_returned_coroutine(engine, workflow_context):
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


async def test_phase_preserves_explicit_result_from_wrapper(engine, workflow_context):
    expected = PhaseResult(Phase.DISCOVERY, success=False, duration=1, quality_score=42)

    async def reject(context: WorkflowContext):
        return expected

    engine.register_phase_handler(Phase.DISCOVERY, lambda ctx: reject(ctx))
    actual = await engine._run_phase(Phase.DISCOVERY, workflow_context)
    assert actual is expected
    assert not actual.success and actual.quality_score == 42
    assert not inspect.isawaitable(actual.output)
