"""Explicit, revision-bound DSH ownership changes. No approvals from command text."""

from __future__ import annotations

import hashlib
import json
import re
from pathlib import Path
from typing import Any

from .project_policy import SESSION_ID, _object, lifecycle, valid_owner
from .review_state import save_workflow_state
from .state_store import StateStore
from .user_directories import ensure_plain_path


def _active(root: Path) -> dict[str, Any]:
    state = _object(StateStore(root).workflow_path)
    if not valid_owner(state) or lifecycle(root, state, enrolled=True) != "active":
        raise ValueError("没有可操作的活动 DSH 工作项。")
    if state.get("dsh_spec_intent"):
        raise ValueError("请先核对未完成的规格写入。")
    return state


def _request_path(root: Path, request: str) -> Path:
    if not re.fullmatch("[a-f0-9]{24}", request):
        raise ValueError("交接请求标识无效。")
    file = root / ".fundev" / "review-state" / "dsh-handoffs" / (request + ".json")
    ensure_plain_path(file)
    return file


def request_handoff(root: Path, session: str) -> dict[str, Any]:
    from .integrations.managed_content import atomic_write

    state = _active(root)
    if not SESSION_ID.fullmatch(session) or session == state["dsh_binding"]["session_id"]:
        raise ValueError("请选择不同的目标会话。")
    request = _ticket_id(state["work_item_id"], state["revision"], session)
    result = {"item": state["work_item_id"], "revision": state["revision"], "request": request}
    atomic_write(_request_path(root, request), json.dumps({**result, "session": session}).encode())
    return result


def _ticket_id(item: str, revision: int, session: str) -> str:
    return hashlib.sha256(f"{item}:{revision}:{session}".encode()).hexdigest()[:24]


def _short(session: str) -> str:
    return hashlib.sha256(session.encode()).hexdigest()[:10]


def operate(
    root: Path, action: str, item: str, revision: int, *, request: str = "", confirm: bool = False
) -> dict[str, Any]:
    state = _active(root)
    if (
        action not in ("handoff", "cancel")
        or state["revision"] != revision
        or state["work_item_id"] != item
    ):
        raise ValueError("任务或修订已变化，请刷新状态后重试。")
    owner = state["dsh_binding"]
    result = {
        "item": item,
        "revision": revision,
        "stage": state.get("current_stage", ""),
        "from_session": _short(owner["session_id"]),
        "operation": action,
        "confirmed": confirm,
    }
    if action == "handoff":
        ticket = _object(_request_path(root, request))
        target = ticket.get("session")
        if (
            ticket.get("request") != request
            or ticket.get("item") != item
            or ticket.get("revision") != revision
            or not isinstance(target, str)
            or not SESSION_ID.fullmatch(target)
            or target == owner["session_id"]
            or request != _ticket_id(item, revision, target)
        ):
            raise ValueError("交接请求与当前任务不匹配。")
        result["to_session"] = _short(target)
        spec = state.get("dsh_spec_binding")
        if spec is not None:
            if (
                not isinstance(spec, dict)
                or spec.get("session") != owner["session_id"]
                or spec.get("item") != item
            ):
                raise ValueError("规格归属不匹配。")
            spec["session"] = target
        owner["session_id"] = target
    else:
        state.update(status="cancelled", current_step_label="操作者已明确取消工作项")
    if confirm:
        state.update(
            reason="操作者明确确认交接" if action == "handoff" else "操作者明确取消任务",
            evidence=f"DSH {action} {item} r{revision}",
        )
        save_workflow_state(root, state, expected_revision=revision)
        result["revision"] = revision + 1
    return result
