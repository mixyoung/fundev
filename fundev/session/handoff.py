"""Bound, non-authoritative recovery notes for StateStore's existing session brief."""

from __future__ import annotations

import json
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

from ..artifact_utils import work_item_identity_from_snapshot
from ..atomic_io import atomic_write_text
from ..session_checkpoint import CHECKPOINT_DIR
from ..user_directories import ensure_plain_path
from ..utils.redaction import redact_secrets
from .brief import load_primary_objective

NOTES = {
    "decision": "决定及理由",
    "files": "相关文件",
    "verification": "验证命令、环境与实际结果",
    "excluded": "已排除的尝试",
    "risk": "剩余风险",
    "next": "下一步",
}
TRIGGERS = {
    "pressure": "上下文预算不足",
    "interrupt": "中断前",
    "switch": "切换执行者",
    "blocker": "遇到阻塞",
}


def _clean(value: Any) -> str:
    return " ".join(redact_secrets(str(value), hide_home=True).split())[:480]


def _notes_path(root: Path) -> Path:
    path = root / CHECKPOINT_DIR / "handoff.json"
    ensure_plain_path(path)
    return path


def _previous(root: Path, state: dict[str, Any]) -> dict:
    path = _notes_path(root)
    if not path.is_file():
        return {}
    data = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(data, dict) or not isinstance(data.get("notes"), dict):
        raise ValueError("交接记录格式无效")
    identity = work_item_identity_from_snapshot(root, state)
    if (
        not identity.valid
        or not identity.work_item_id
        or data.get("item") != identity.work_item_id
        or data.get("change") != identity.active_change_id
        or int(data["revision"]) > int(state.get("revision", 0))
    ):
        return {}
    return data


def save_handoff(root: Path, trigger: str, **notes: str) -> Path:
    from ..state_store import StateStore

    store = StateStore(root)
    ensure_plain_path(store.lock_path)
    ensure_plain_path(store.session_brief_path)
    if trigger not in TRIGGERS or notes.keys() - NOTES.keys():
        raise ValueError("交接原因或字段无效")
    with store.exclusive_commit():
        state = store.load_workflow()
        identity = work_item_identity_from_snapshot(store.project_dir, state)
        if not identity.work_item_id or not identity.valid:
            raise ValueError("当前无有效工作项，不能写入交接记录")
        saved = _previous(store.project_dir, state).get("notes", {})
        saved.update({key: _clean(value) for key, value in notes.items() if value})
        payload = {
            "item": identity.work_item_id,
            "change": identity.active_change_id,
            "revision": state.get("revision", 0),
            "trigger": trigger,
            "at": datetime.now(UTC).isoformat(),
            "notes": saved,
        }
        atomic_write_text(
            _notes_path(store.project_dir), json.dumps(payload, ensure_ascii=False, indent=2)
        )
        if store.session_brief_health().get("current"):
            from .brief import SessionBrief

            raw = store.session_brief_path.read_text(encoding="utf-8")
            section = "\n".join(recovery_lines(store.project_dir, state)[2:])
            updated = SessionBrief._replace_section_preserving_header(raw, "执行交接", section)
            atomic_write_text(store.session_brief_path, updated)
        else:
            store._refresh_session_brief(state)
    return store.session_brief_path


def recovery_lines(root: Path, state: dict[str, Any]) -> list[str]:
    from ..specs.manager import ChangeManager

    identity = work_item_identity_from_snapshot(root, state)
    if not identity.valid or not identity.work_item_id:
        return []
    lines = ["", "## 执行交接", ""]
    anchor = load_primary_objective(root)
    if (
        anchor
        and anchor.work_item_id == identity.work_item_id
        and (not anchor.change_id or anchor.change_id == identity.active_change_id)
    ):
        lines.append("- 已锁定目标 " + _clean(anchor.objective))
        lines.extend("- 已确认边界 " + _clean(c) for c in anchor.constraints[:5])
    else:
        lines.append("- 未锁定主目标，继续前核对原始需求与确认记录。")
    progress = state.get("engine_progress")
    if isinstance(progress, dict) and progress.get("work_item_id") == identity.work_item_id:
        lines.append("- 流水线当前阶段 " + _clean(progress.get("canonical_phase", "未知")))
        if progress.get("last_failure"):
            lines.append("- 最近失败或中断 " + _clean(progress["last_failure"]))
    if identity.active_change_id:
        path = root / ".fundev" / "changes" / identity.active_change_id / "tasks.md"
        ensure_plain_path(path)
        if path.is_file():
            tasks = ChangeManager(root)._parse_tasks(path.read_text(encoding="utf-8"))
            lines.append(f"- 任务进度见 {path.relative_to(root).as_posix()}，进度勾选不代表验收。")
            for completed, label in [(True, "已执行"), (False, "待处理")]:
                group = [t for t in tasks if (t.status.value == "completed") == completed]
                for task in group[:4]:
                    lines.append(
                        f"- {label} " + _clean(f"{task.id} {task.title} {task.blocked_reason}")
                    )
        lines.append(f"- 验收依据与受阻项请核对 fundev spec show {identity.active_change_id}")
    previous = _previous(root, state)
    if previous:
        lines.append(
            f"- 上次交接于修订 {previous['revision']}（{TRIGGERS[previous['trigger']]}），历史备注需对照当前文件复核。"
        )
        lines.extend(
            f"- {label} " + _clean(previous["notes"][key])
            for key, label in NOTES.items()
            if key in previous["notes"]
        )
    lines.append("- 恢复时先核对阶段、授权和原始证据，交接记录不能产生确认。")
    return lines
