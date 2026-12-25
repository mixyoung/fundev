"""Read-only release inspections. Never publish a partial or historical result as current."""

import asyncio
import json
from collections.abc import Callable
from pathlib import Path
from threading import Event, Lock
from typing import Any

from fastapi import HTTPException, Request

from fundev.release_readiness import ReleaseReadinessEvaluator
from fundev.reviewers.source_inventory import scan_cancellation
from fundev.user_directories import ensure_plain_path

_active: set[tuple[Path, str]] = set()
_lock = Lock()


async def inspect_release(
    root: Path, kind: str, evaluate: Callable[[], dict[str, Any]], request: Request | None
) -> dict[str, Any]:
    cancelled = Event()
    key = (root, kind)

    def run() -> dict[str, Any]:
        with _lock:
            if key in _active or len(_active) >= 4:
                raise HTTPException(409, "已有检查正在执行，请稍后再试。")
            _active.add(key)
        token = scan_cancellation.set(cancelled)
        try:
            return evaluate()
        finally:
            scan_cancellation.reset(token)
            with _lock:
                _active.discard(key)

    task = asyncio.create_task(asyncio.to_thread(run))
    try:
        if request is not None:
            while not task.done():
                await asyncio.wait({task}, timeout=0.25)
                if not task.done() and await request.is_disconnected():
                    cancelled.set()
                    break
        return await task
    except asyncio.CancelledError:
        if cancelled.is_set():
            raise HTTPException(499, "已取消检查") from None
        raise
    finally:
        cancelled.set()


def saved_reports(root: Path) -> dict[str, Any]:
    """Return only historical metadata for the exact current target. No evaluation."""
    target = ReleaseReadinessEvaluator(root, persist_artifacts=False)
    reports = []
    for kind in ("release-readiness", "proof-pack"):
        path = root / "output" / f"{target.project_name}-{kind}.json"
        try:
            if path.parent != root / "output":
                continue
            ensure_plain_path(path)
            if not path.is_file() or path.stat().st_size > 8 * 1024 * 1024:
                continue
            data = json.loads(path.read_bytes())
            if (
                not isinstance(data, dict)
                or data.get("project_name") != target.project_name
                or data.get("target_version") != target.target_version
                or not isinstance(data.get("generated_at"), str)
            ):
                continue
            reports.append({"name": path.name, "generated_at": data["generated_at"]})
        except (ValueError, OSError, RecursionError):
            continue
    return {"reports": reports}
