"""Cooperative phase deadlines. Cancellation stops dispatch and drains owned work."""

from __future__ import annotations

import asyncio
import inspect
import time
from collections.abc import Callable, Coroutine
from contextvars import ContextVar
from threading import Event
from typing import Any, TypeVar

from ..exceptions import PhaseExecutionError

T = TypeVar("T")
_signal: ContextVar[Event | None] = ContextVar("phase_cancel", default=None)


class WorkflowStoppedError(Exception):
    """An explicit stop request, distinct from a failed or skippable phase."""


def cancellation_signal() -> Event | None:
    return _signal.get()


def check_cancelled() -> None:
    signal = cancellation_signal()
    if signal is not None and signal.is_set():
        raise WorkflowStoppedError("当前阶段已收到停止请求")


async def blocking(fn: Callable[..., T], /, *args: Any, **kwargs: Any) -> T:
    """Use the loop's bounded pool. Do not abandon an in-flight writer on cancellation."""

    def call() -> T:
        check_cancelled()
        return fn(*args, **kwargs)

    task = asyncio.create_task(asyncio.to_thread(call))
    try:
        return await asyncio.shield(task)
    except asyncio.CancelledError:
        signal = cancellation_signal()
        if signal is not None:
            signal.set()
        # A queued call sees the signal before executing. Running threads must cooperate.
        late = (await asyncio.gather(task, return_exceptions=True))[0]
        if inspect.iscoroutine(late):
            late.close()
        raise


async def execute_phase(
    phase: str,
    invoke: Callable[[], Coroutine[Any, Any, T]],
    timeout: float,
    stop_requested: Callable[[], bool] | None,
) -> T:
    """A single monotonic budget includes queue time, preparation and retries."""
    start = time.monotonic()
    signal = Event()
    token = _signal.set(signal)
    task: asyncio.Task[T] | None = None
    try:
        while True:
            elapsed = time.monotonic() - start
            if stop_requested and stop_requested():
                raise WorkflowStoppedError(f"已停止阶段 {phase}")
            remaining = timeout - elapsed
            if remaining <= 0:
                raise PhaseExecutionError(
                    phase=phase,
                    message=f"阶段 {phase} 超时（限制 {timeout} 秒）",
                    details={"timeout": timeout, "duration": elapsed},
                )
            if task is None:
                task = asyncio.create_task(invoke())
            if task.done():
                return task.result()
            await asyncio.wait({task}, timeout=min(0.1, remaining) if stop_requested else remaining)
    finally:
        _signal.reset(token)
        if task is not None:
            if not task.done():
                signal.set()
                task.cancel()
                await asyncio.gather(task, return_exceptions=True)
            elif not task.cancelled():
                # Retrieve an exception even if stop and completion raced.
                task.exception()
