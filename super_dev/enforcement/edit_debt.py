"""Edit-Debt 追踪器与防漂移提醒生成。

借鉴 DeepSeek Harness / LocalHarness 的编辑债务账本思路：
- 记录自上次验证通过后新增/修改的待验证源码文件清单与连续编辑步数；
- 普通宿主事件仅记账和提醒，不把命令说明或工具通知当作验证和清账证明；
- 每隔 N 次编辑（默认 10 步）输出一次结合 ``AGENTS.md``、主目标锚点与变更摘要的防漂移提醒；
- 严格作为绑定主工作区与门禁下的轻量账本，不竞争 9 阶段主流程所有权。
"""

from __future__ import annotations

import json
import subprocess  # nosec B404
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from ..atomic_io import atomic_write_text
from ..policy.manager import PipelinePolicyManager
from ..state_store import StateStore

_IGNORED_DEBT_PREFIXES = (
    ".super-dev/",
    "output/",
    ".git/",
    "__pycache__/",
    ".pytest_cache/",
    ".mypy_cache/",
    ".ruff_cache/",
)


def _utc_now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


@dataclass
class EditDebtState:
    """`.super-dev/edit-debt.json` 的持久化状态模型。"""

    pending_files: list[str] = field(default_factory=list)
    edits_since_verify: int = 0
    total_edits: int = 0
    last_edit_at: str = ""
    last_verified_at: str = ""
    last_verify_command: str = ""
    recent_history: list[dict[str, Any]] = field(default_factory=list)
    integrity_error: str = ""
    pending_verifications: dict[str, dict[str, Any]] = field(default_factory=dict)
    last_verification: dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        return {
            "pending_files": list(self.pending_files),
            "pending_count": len(self.pending_files),
            "edits_since_verify": self.edits_since_verify,
            "total_edits": self.total_edits,
            "last_edit_at": self.last_edit_at,
            "last_verified_at": self.last_verified_at,
            "last_verify_command": self.last_verify_command,
            "recent_history": list(self.recent_history[-20:]),
            "integrity_error": self.integrity_error,
            "pending_verifications": self.pending_verifications,
            "last_verification": self.last_verification,
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> EditDebtState:
        raw_pending = data.get("pending_files", [])
        if not isinstance(raw_pending, list) or not all(isinstance(p, str) for p in raw_pending):
            raise ValueError("pending_files 必须为路径列表")
        for key in ("pending_verifications", "last_verification"):
            if not isinstance(data.get(key, {}), dict):
                raise ValueError(f"{key} 必须为对象")
        pending = [
            str(item).replace("\\", "/").removeprefix("./")
            for item in (raw_pending if isinstance(raw_pending, list) else [])
            if str(item).strip()
        ]
        raw_history = data.get("recent_history", [])
        history = (
            [dict(entry) for entry in raw_history if isinstance(entry, dict)]
            if isinstance(raw_history, list)
            else []
        )
        return cls(
            pending_files=list(dict.fromkeys(pending)),
            edits_since_verify=max(0, int(data.get("edits_since_verify", 0) or 0)),
            total_edits=max(0, int(data.get("total_edits", 0) or 0)),
            last_edit_at=str(data.get("last_edit_at", "") or ""),
            last_verified_at=str(data.get("last_verified_at", "") or ""),
            last_verify_command=str(data.get("last_verify_command", "") or ""),
            recent_history=history[-20:],
            integrity_error=str(data.get("integrity_error", "")),
            pending_verifications=dict(data.get("pending_verifications", {})),
            last_verification=dict(data.get("last_verification", {})),
        )


class EditDebtTracker:
    """追踪 `.super-dev/edit-debt.json` 的轻量编辑债务与防漂移检查。"""

    def __init__(self, project_dir: Path) -> None:
        self.project_dir = Path(project_dir).resolve()
        self.debt_file = self.project_dir / ".super-dev" / "edit-debt.json"

    def normalize_rel_path(self, file_path: str) -> str:
        raw = str(file_path or "").strip()
        if not raw:
            return ""
        candidate = Path(raw.replace("\\", "/"))
        try:
            rel = (self.project_dir / candidate).resolve().relative_to(self.project_dir).as_posix()
        except (ValueError, OSError):
            return ""
        if any(rel == p.rstrip("/") or rel.startswith(p) for p in _IGNORED_DEBT_PREFIXES):
            return ""
        return rel

    def load(self) -> EditDebtState:
        try:
            payload = json.loads(self.debt_file.read_text(encoding="utf-8"))
            if not isinstance(payload, dict):
                raise ValueError("编辑债务必须为对象")
            state = EditDebtState.from_dict(payload)
            if any(self.normalize_rel_path(p) != p for p in state.pending_files):
                raise ValueError("编辑债务包含非法或排除路径")
            return state
        except FileNotFoundError:
            return EditDebtState()
        except (OSError, UnicodeError, TypeError, ValueError) as exc:
            return EditDebtState(integrity_error=f"编辑债务损坏或不可读，未验证：{exc}")

    def save(self, state: EditDebtState) -> Path:
        self.debt_file.parent.mkdir(parents=True, exist_ok=True)
        if state.integrity_error:
            raise ValueError(state.integrity_error)
        atomic_write_text(
            self.debt_file, json.dumps(state.to_dict(), ensure_ascii=False, indent=2) + "\n"
        )
        return self.debt_file

    def record_edit(
        self,
        file_path: str,
        *,
        tool_name: str = "Edit",
        drift_interval: int | None = None,
    ) -> dict[str, Any]:
        with StateStore(self.project_dir).exclusive_commit():
            return self._record_edit(file_path, tool_name=tool_name, drift_interval=drift_interval)

    def _record_edit(
        self, file_path: str, *, tool_name: str, drift_interval: int | None
    ) -> dict[str, Any]:
        policy = PipelinePolicyManager(self.project_dir).load()
        interval = max(
            1, drift_interval if drift_interval is not None else policy.drift_reminder_interval
        )
        rel = self.normalize_rel_path(file_path)
        state = self.load()
        if not rel:
            return {
                "recorded": False,
                "file": "",
                "pending_count": len(state.pending_files),
                "edits_since_verify": state.edits_since_verify,
                "drift_reminder_due": False,
                "pending_files": list(state.pending_files),
            }

        now = _utc_now_iso()
        if rel not in state.pending_files:
            state.pending_files.append(rel)
        state.edits_since_verify += 1
        state.total_edits += 1
        state.last_edit_at = now
        state.recent_history.append({"action": "edit", "tool": tool_name, "file": rel, "at": now})
        state.recent_history = state.recent_history[-20:]
        self.save(state)

        drift_due = state.edits_since_verify > 0 and (state.edits_since_verify % interval == 0)
        return {
            "recorded": True,
            "file": rel,
            "pending_count": len(state.pending_files),
            "edits_since_verify": state.edits_since_verify,
            "drift_reminder_due": drift_due,
            "pending_files": list(state.pending_files),
        }

    def evaluate_policy(
        self,
        *,
        policy_mode: str | None = None,
        max_unverified_files: int | None = None,
        target_file: str = "",
    ) -> dict[str, Any]:
        policy = PipelinePolicyManager(self.project_dir).load()
        mode = (policy_mode or policy.edit_check_policy or "advise").strip().lower()
        limit = max(
            1,
            (
                max_unverified_files
                if max_unverified_files is not None
                else policy.max_unverified_files
            ),
        )
        state = self.load()
        rel_target = self.normalize_rel_path(target_file) if target_file else ""
        if state.integrity_error and mode != "off" and (not target_file or rel_target):
            return {
                "allowed": mode != "enforce",
                "action": "block" if mode == "enforce" else "warn",
                "mode": mode,
                "pending_count": 0,
                "pending_files": [],
                "max_unverified_files": limit,
                "message": state.integrity_error,
            }
        if mode == "off" or (target_file and not rel_target):
            return {
                "allowed": True,
                "action": "allow",
                "mode": mode,
                "pending_count": len(state.pending_files),
                "max_unverified_files": limit,
                "pending_files": list(state.pending_files),
                "message": (
                    "编辑债务策略已关闭。"
                    if mode == "off"
                    else "目标不计入源码编辑债务。务必继续遵守项目权限边界。"
                ),
            }

        target_already_dirty = bool(rel_target and rel_target in state.pending_files)
        exceeded = len(state.pending_files) >= limit and not target_already_dirty
        if not exceeded:
            return {
                "allowed": True,
                "action": "allow",
                "mode": mode,
                "pending_count": len(state.pending_files),
                "max_unverified_files": limit,
                "pending_files": list(state.pending_files),
                "message": (
                    f"未验证编辑债务在阈值内 ({len(state.pending_files)}/{limit})。"
                    if state.pending_files
                    else "当前无未验证编辑债务。"
                ),
            }

        if mode == "enforce":
            return {
                "allowed": False,
                "action": "block",
                "mode": "enforce",
                "pending_count": len(state.pending_files),
                "max_unverified_files": limit,
                "pending_files": list(state.pending_files),
                "message": (
                    f"Edit-debt blocked: 已有 {len(state.pending_files)} 个未验证修改文件达到上限 {limit} "
                    f"({', '.join(state.pending_files[:5])})。请在当前阶段允许测试时显式运行限定验证，再修改新文件。"
                ),
            }

        return {
            "allowed": True,
            "action": "warn",
            "mode": "advise",
            "pending_count": len(state.pending_files),
            "max_unverified_files": limit,
            "pending_files": list(state.pending_files),
            "message": (
                f"Edit-debt advise: 当前累计 {len(state.pending_files)} 个未验证修改文件 "
                f"(阈值 {limit}: {', '.join(state.pending_files[:5])})，建议在当前阶段允许时显式运行限定验证。"
            ),
        }

    def clear_debt(
        self,
        *,
        command: str = "",
        files: list[str] | None = None,
    ) -> EditDebtState:
        with StateStore(self.project_dir).exclusive_commit():
            return self._clear_debt(command=command, files=files)

    def _clear_debt(self, *, command: str, files: list[str] | None) -> EditDebtState:
        state = self.load()
        if state.integrity_error:
            raise ValueError(state.integrity_error)
        now = _utc_now_iso()
        if files is not None:
            cleared = {self.normalize_rel_path(item) for item in files}
            state.pending_files = [item for item in state.pending_files if item not in cleared]
        else:
            state.pending_files = []
        state.edits_since_verify = 0 if not state.pending_files else state.edits_since_verify
        state.last_verified_at = now
        state.last_verify_command = str(command or "").strip()[:240]
        state.recent_history.append(
            {"action": "verify_clear", "command": state.last_verify_command, "at": now}
        )
        state.recent_history = state.recent_history[-20:]
        self.save(state)
        return state


def build_drift_reminder(
    project_dir: Path,
    *,
    edits_since_verify: int,
    pending_files: list[str],
) -> str:
    """生成每 N 步编辑后的周期防漂移提醒（结合主目标锚点、AGENTS 规范与 diff 摘要）。"""
    root = Path(project_dir).resolve()
    objective = ""
    primary_file = root / ".super-dev" / "primary-task.json"
    if primary_file.is_file():
        try:
            payload = json.loads(primary_file.read_text(encoding="utf-8"))
            if isinstance(payload, dict):
                objective = str(payload.get("objective", "")).strip()
        except (OSError, json.JSONDecodeError):
            objective = ""

    diff_stat = ""
    try:
        proc = subprocess.run(  # nosec B603 B607
            ["git", "diff", "--stat"],
            cwd=root,
            capture_output=True,
            text=True,
            timeout=5,
            check=False,
        )
        if proc.returncode == 0 and proc.stdout.strip():
            diff_lines = proc.stdout.strip().splitlines()
            diff_stat = diff_lines[-1].strip() if diff_lines else ""
    except (OSError, subprocess.SubprocessError):
        diff_stat = ""

    agents_hint = "AGENTS.md" if (root / "AGENTS.md").is_file() else "工作区规范"
    lines = [
        f"[Super Dev Drift Guard] 已连续编辑 {edits_since_verify} 步未完成验证（未验证文件 {len(pending_files)} 个）。",
    ]
    if objective:
        lines.append(f"- 原始主目标: {objective[:180]}")
    if pending_files:
        lines.append(f"- 待验证文件: {', '.join(pending_files[:6])}")
    if diff_stat:
        lines.append(f"- Git diff 摘要: {diff_stat}")
    lines.append(
        f"- 自检动作: 对照 {agents_hint} 与当前变更，在当前阶段允许时显式运行限定验证；"
        "仅清除有覆盖依据且版本仍匹配的项，普通工具通知不清除记录。"
    )
    return "\n".join(lines)
