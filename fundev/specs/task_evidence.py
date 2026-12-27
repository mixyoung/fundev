"""Evidence attached to existing Spec tasks. Never execute instructions from project files."""

from __future__ import annotations

import hashlib
import json
import re
from dataclasses import dataclass, field
from datetime import UTC, datetime
from pathlib import Path, PureWindowsPath

from ..artifact_utils import resolve_work_item_identity
from ..atomic_io import atomic_write_text
from ..extensions.builtins.fresh_verification import parse_junit_summary
from ..state_store import StateStore
from ..user_directories import ensure_plain_path
from .models import Task, TaskStatus


def receipt_path(change_id: str, task_id: str) -> str:
    if not re.fullmatch(r"[\w-][\w.-]*", change_id) or not re.fullmatch(r"[\w-][\w.-]*", task_id):
        raise ValueError("工作项或任务编号无效")
    return f".fundev/evidence/tasks/{change_id}/{task_id}.json"


def specify(task: Task, change_id: str, surface: str, outcomes: list[str]) -> None:
    task.acceptance_criteria = [" ".join(item.split()) for item in outcomes if item.strip()]
    task.affected_surfaces = [surface]
    task.verification_method = "按验收场景运行项目测试，核对预期与异常路径，用 fundev spec verify 关联 JUnit 明细与实现文件。"
    task.evidence_refs = [receipt_path(change_id, task.id)]


def sequence_loop(tasks: list[Task]) -> None:
    """Use a dependency-free path within each implementation phase, never reorder the DAG."""
    for surface in ("frontend", "backend", "implementation"):
        group = [t for t in tasks if t.affected_surfaces == [surface]]
        ids = {t.id for t in group}
        roots = [t for t in group if not ids.intersection(t.dependencies)]
        if not roots:
            continue
        first = roots[0]
        first.description = ("先验证最小闭环，覆盖关键路径与失败恢复。" + first.description).strip()
        for task in roots[1:]:
            task.dependencies.append(first.id)


def _path(root: Path, name: str) -> Path:
    if (
        not isinstance(name, str)
        or not name
        or PureWindowsPath(name).anchor
        or ":" in name
        or "\\" in name
        or any(p in {"", ".", ".."} or p.endswith((" ", ".")) for p in name.split("/"))
    ):
        raise ValueError("请使用项目内相对路径")
    path = root / name
    ensure_plain_path(path)
    if not path.resolve().is_relative_to(root):
        raise ValueError("证据越出项目目录")
    return path


def _digest(path: Path) -> str:
    if not path.is_file() or path.stat().st_size == 0:
        raise ValueError(f"文件缺失或为空 {path.name}")
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def _definition(task: Task) -> str:
    data = [
        task.id,
        task.title,
        task.description,
        task.dependencies,
        task.spec_refs,
        task.contract_fields(),
    ]
    return hashlib.sha256(json.dumps(data, sort_keys=True).encode()).hexdigest()


def _validate(task: Task, change_id: str) -> None:
    if task.blocked_reason:
        raise ValueError("任务受阻，须先解决并更新受阻原因")
    if (
        not task.acceptance_criteria
        or not task.verification_method.strip()
        or not task.affected_surfaces
        or not all(x.strip() for x in [*task.affected_surfaces, *task.acceptance_criteria])
        or task.evidence_refs != [receipt_path(change_id, task.id)]
    ):
        raise ValueError("验收条件、范围、验证方法或任务证据位置无效")


def _inputs(
    root: Path,
    task: Task,
    change_id: str,
    report: str,
    sources: list[str],
    cases: list[str],
    dependencies: set[Path],
) -> dict:
    _validate(task, change_id)
    if not isinstance(sources, list) or not sources or not isinstance(cases, list) or not cases:
        raise ValueError("需要实现文件和用例名称")
    if not all(isinstance(x, str) and x.strip() for x in cases) or len(set(cases)) != len(cases):
        raise ValueError("用例名无效或重复")
    path = _path(root, report)
    dependencies.add(path)
    hashes = {}
    for name in sources:
        source = _path(root, name)
        if (
            source == path
            or source.suffix.lower() in {".md", ".rst", ".log", ".txt"}
            or name.split("/")[0].lower() in {".git", ".fundev"}
        ):
            raise ValueError("需要关联实际实现文件")
        dependencies.add(source)
        hashes[name] = _digest(source)
        if source.stat().st_mtime_ns > path.stat().st_mtime_ns:
            raise ValueError("报告早于当前实现，请重新验证")
    if not path.is_file() or path.stat().st_size > 64 * 1024 * 1024:
        raise ValueError("测试报告不存在或过大")
    summary = parse_junit_summary(path, required_cases=tuple(cases))
    if not summary.executed or summary.failures or summary.errors or summary.skipped:
        raise ValueError("测试失败、跳过或未执行")
    return {
        "change": change_id,
        "task": task.id,
        "definition": _definition(task),
        "report": report,
        "report_digest": summary.junit_digest,
        "cases": cases,
        "sources": sources,
        "hashes": hashes,
        "executed": summary.executed,
    }


@dataclass
class TaskReview:
    issues: dict[str, str] = field(default_factory=dict)
    verified: set[str] = field(default_factory=set)
    dependencies: set[Path] = field(default_factory=set)

    def require(self) -> None:
        if self.issues:
            key = next(iter(self.issues))
            raise ValueError(f"任务 {key} 未通过验收，{self.issues[key]}")


def review_tasks(root: Path, change_id: str, tasks: list[Task]) -> TaskReview:
    result = TaskReview()
    index = {t.id: t for t in tasks}
    if not any(t.has_contract for t in tasks):
        return result
    if len(index) != len(tasks):
        result.issues["tasks"] = "任务编号重复"
        return result
    from ..workflow_guard import docs_gate_status

    docs = docs_gate_status(root)
    pending = {t.id: t for t in tasks if t.has_contract}
    while pending:
        ready = [t for t in pending.values() if not pending.keys() & set(t.dependencies)]
        if not ready:
            result.issues.update(dict.fromkeys(pending, "任务依赖循环"))
            break
        for task in ready:
            del pending[task.id]
            try:
                _validate(task, change_id)
                for dep in task.dependencies:
                    if (
                        dep not in index
                        or index[dep].status != TaskStatus.COMPLETED
                        or dep in result.issues
                    ):
                        raise ValueError(f"前置任务 {dep} 缺失、未完成或未通过验收")
                path = _path(root, task.evidence_refs[0])
                result.dependencies.add(path)
                if task.status != TaskStatus.COMPLETED or not path.is_file():
                    raise ValueError("缺少完成进度或验收记录，请执行 fundev spec verify")
                if path.stat().st_size > 1024 * 1024:
                    raise ValueError("验收记录过大")
                data = json.loads(path.read_text(encoding="utf-8"))
                if not isinstance(data, dict) or data.get("status") != "passed":
                    raise ValueError("最近一次验证未通过")
                if (
                    not docs["confirmed"]
                    or data.get("docs_digest") != docs["artifact_binding"]["digest"]
                ):
                    raise ValueError("文档已变化或尚未确认，请核对任务与当前场景")
                recorded = data["binding"]
                expected = _inputs(
                    root,
                    task,
                    change_id,
                    recorded["report"],
                    recorded["sources"],
                    recorded["cases"],
                    result.dependencies,
                )
                if data.get("binding") != expected:
                    raise ValueError("任务、实现或报告已变化，请重新验证")
                result.verified.add(task.id)
            except (ValueError, OSError, KeyError, TypeError) as exc:
                result.issues[task.id] = (
                    str(exc) if isinstance(exc, ValueError) else "证据缺失或不可读"
                )
    return result


def inspect_active_tasks(root: Path) -> TaskReview:
    from .manager import ChangeManager

    root = root.resolve()
    identity = resolve_work_item_identity(root)
    item = identity.active_change_id
    if not identity.valid:
        return TaskReview(issues={"tasks": "当前工作项绑定无效，无法核对验收依据"})
    if not item:
        return TaskReview()
    try:
        path = _path(root, f".fundev/changes/{item}/tasks.md")
        records = _path(root, f".fundev/evidence/tasks/{item}")
        if not path.is_file():
            if records.is_dir() and any(records.glob("*.json")):
                return TaskReview(issues={"tasks": "存在任务验收记录，但清单缺失"})
            return TaskReview()
        tasks = ChangeManager(root)._parse_tasks(path.read_text(encoding="utf-8"))
        result = review_tasks(root, item, tasks)
        if records.is_dir():
            recorded = {p.stem for p in records.glob("*.json")}
            if recorded and not tasks:
                result.issues["tasks"] = "未找到可读取的任务，请核对清单"
            for task in tasks:
                if task.id in recorded and not task.has_contract:
                    result.issues[task.id] = "已有验收记录的任务缺少验收条件"
        if result.issues or result.verified:
            result.dependencies.add(path)
        return result
    except (ValueError, OSError):
        return TaskReview(issues={"tasks": "当前工作项的任务清单不可安全读取"})


def verify_task(
    root: Path, change_id: str, task_id: str, *, report: str, sources: list[str], cases: list[str]
) -> Path:
    """Bind a named test result, without launching a tool or modifying an approval."""
    from ..workflow_guard import require_bound_work_item, require_preview_confirmation
    from .manager import ChangeManager

    root = root.resolve()
    manager = ChangeManager(root)
    receipt = _path(root, receipt_path(change_id, task_id))
    with StateStore(root).exclusive_commit():
        identity = resolve_work_item_identity(root)
        if not identity.valid or identity.active_change_id != change_id:
            raise ValueError("只能验证当前已绑定工作项")
        docs = require_bound_work_item(root, change_id, action="spec_verify")
        if not docs["confirmed"]:
            raise ValueError("仅能验证已确认文档的任务")
        _path(root, f".fundev/changes/{change_id}/tasks.md")
        change = manager.load_change(change_id)
        task = change.get_task_by_id(task_id) if change else None
        if not task or not change or len({t.id for t in change.tasks}) != len(change.tasks):
            raise ValueError("任务不存在或编号重复")
        from ..integrations.dsh_plugin_bridge import _bound_progress_context

        bound = _bound_progress_context(manager, change)
        if not bound and StateStore(root).load_workflow().get("dsh_binding"):
            raise ValueError("宿主任务缺少有效规格绑定")
        _validate(task, change_id)
        if task.affected_surfaces != ["frontend"]:
            require_preview_confirmation(root, action="spec_verify", requested_phases=["quality"])
        prior = review_tasks(root, change_id, change.tasks)
        for dep in task.dependencies:
            parent = change.get_task_by_id(dep)
            if not parent or parent.status != TaskStatus.COMPLETED or dep in prior.issues:
                raise ValueError(f"前置任务 {dep} 尚未就绪")
        now = datetime.now(UTC).isoformat()
        try:
            binding = _inputs(root, task, change_id, report, sources, cases, set())
        except (ValueError, OSError):
            atomic_write_text(receipt, json.dumps({"status": "failed", "at": now}))
            raise
        payload = {
            "at": now,
            "status": "passed",
            "binding": binding,
            "docs_digest": docs["artifact_binding"]["digest"],
        }
        atomic_write_text(receipt, json.dumps(payload, ensure_ascii=False, indent=2))
        if task.status != TaskStatus.COMPLETED and not bound:
            from ..atomic_io import atomic_write_bytes
            from ..integrations.dsh_plugin_bridge import _progress_bytes

            path = manager.get_change_path(change_id) / "tasks.md"
            raw = path.read_bytes()
            if (
                manager._fingerprints({"tasks.md": raw})["tasks.md"]
                != getattr(change, "_loaded_files")["tasks.md"]
            ):
                raise ValueError("任务清单已改变，请重新核验")
            atomic_write_bytes(
                path, _progress_bytes("tasks.md", raw, {"task_statuses": {task_id: "completed"}})
            )
            return receipt
    if task.status != TaskStatus.COMPLETED:
        task.status = TaskStatus.COMPLETED
        manager.save_change(change)
    return receipt
