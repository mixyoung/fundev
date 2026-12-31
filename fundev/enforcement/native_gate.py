"""Synchronous, read-only checks for local Codex and Claude tool calls."""

from __future__ import annotations

import re
import shlex
from pathlib import Path, PureWindowsPath
from typing import Any

from ..artifact_utils import work_item_identity_from_snapshot
from ..host_write_scope import BASELINE_SUFFIXES, DOC_SUFFIXES, stage_write_scope
from ..state_store import StateStore
from ..user_directories import ensure_plain_path
from ..workflow_guard import require_bound_work_item, require_spec_work_item_binding
from ..workflow_state import detect_pipeline_summary
from .edit_debt import EditDebtTracker


class ToolDeniedError(ValueError):
    """A fixed, safe-to-display explanation for the host."""


_READ_TOOLS = {
    "Read",
    "Glob",
    "Grep",
    "LS",
    "WebSearch",
    "WebFetch",
    "AskUserQuestion",
    "TodoWrite",
    "TaskList",
    "TaskGet",
    "ToolSearch",
    "update_plan",
    "view_image",
    "request_user_input",
    "request_user_input_async",
    "read_file",
    "list_dir",
    "grep_files",
}
_SHELL = {"Bash", "PowerShell", "exec_command", "shell", "shell_command"}
_PROTECTED = {
    ".git",
    ".fundev",
    ".claude",
    ".codex",
    ".agents",
    ".dsh",
    ".zcode",
    "zcode.json",
    ".workbuddy",
    "fundev.yaml",
    "agents.md",
    "agents.local.md",
    "claude.md",
    ".mcp.json",
}
_FRONTEND = {
    ".html",
    ".css",
    ".scss",
    ".js",
    ".mjs",
    ".jsx",
    ".ts",
    ".tsx",
    ".vue",
    ".svelte",
    ".json",
    ".svg",
    ".md",
}
_PATCH_PATH = re.compile(r"^\*\*\* (?:Add File|Delete File|Update File|Move to): (.+)$")


def _working_directory(root: Path, payload: dict[str, Any]) -> Path:
    cwd = Path(payload.get("cwd", root))
    if not cwd.is_absolute() or not cwd.is_relative_to(root) or ".." in cwd.parts:
        raise ToolDeniedError("工作目录不在当前项目内")
    ensure_plain_path(cwd)
    return cwd


def edit_targets(root: Path, payload: dict[str, Any]) -> list[str]:
    """Resolve every target, including both sides of a rename, relative to the actual cwd."""
    cwd = _working_directory(root, payload)
    data = payload["tool_input"]
    names: list[str] = []
    if payload["tool_name"] == "apply_patch":
        lines = data["command"].strip().splitlines()
        if not lines or lines[0] != "*** Begin Patch" or lines[-1] != "*** End Patch":
            raise ToolDeniedError("补丁边界不完整")
        for line in lines[1:-1]:
            if line.lstrip().startswith("***"):
                if line != line.lstrip():
                    raise ToolDeniedError("无法区分补丁路径与上下文")
                if line == "*** End of File":
                    continue
                match = _PATCH_PATH.fullmatch(line)
                if not match:
                    raise ToolDeniedError("未知补丁指令")
                names.append(match[1])
    else:
        names.append(data.get("file_path") or data.get("notebook_path") or data.get("path"))
    if not names:
        raise ToolDeniedError("缺少修改目标")
    targets = []
    for name in names:
        if not isinstance(name, str) or not name or name != name.strip():
            raise ToolDeniedError("无效的修改目标")
        if any(ord(c) < 32 for c in name):
            raise ToolDeniedError("目标含有控制字符")
        windows = PureWindowsPath(name)
        path = Path(name.replace("\\", "/"))
        if (windows.drive and not path.is_absolute()) or name.startswith(("\\", "//")):
            raise ToolDeniedError("目标路径不明确")
        if ".." in path.parts or any(
            p.endswith((" ", ".")) or ":" in p for p in windows.parts[1 if windows.anchor else 0 :]
        ):
            raise ToolDeniedError("不能使用越界路径或路径别名")
        target = cwd / path
        relative = target.relative_to(root)
        ensure_plain_path(target)
        if not relative.parts or (
            target.exists() and (not target.is_file() or target.stat().st_nlink > 1)
        ):
            raise ToolDeniedError("目标必须是普通项目文件")
        targets.append(relative.as_posix())
    return list(dict.fromkeys(targets))


def _read_command(command: str) -> bool:
    # Never infer an arbitrary shell program's effects from the first verb alone.
    return bool(
        re.fullmatch(
            r"pwd|git status(?: --short| -s| -sb)?|git diff(?: --stat| --name-only| --staged)?"
            r"|git log(?: --oneline)?(?: -\d+)?|fundev (?:status|enforce status)"
            r"|(?:ls|cat|Get-ChildItem|Get-Content)(?: [\w./-]+)*"
            r"|rg(?: -n| -i| -l| --files)*(?: [\w./][\w./-]*)*",
            command,
        )
    )


def _spec_command(item: str, command: str) -> bool:
    # Accept the real CLI arguments, not an arbitrary shell tail.
    if not re.fullmatch(r"""[\w ./,:，。：、'"-]+""", command):
        return False
    argv = shlex.split(command)
    return (
        argv[:4] == ["fundev", "spec", "propose", item]
        and "--title" in argv
        and "--description" in argv
        and "--no-scaffold" not in argv
    )


def _revision_matches(gate: dict[str, Any]) -> bool:
    entry = gate.get("ledger_entry", {})
    binding = gate.get("confirmed_artifact_binding")
    return bool(
        gate.get("status") == "revision_requested"
        and gate.get("binding_matches_current")
        and entry.get("status") == "revision_requested"
        and binding
        and entry.get("artifact_binding") == binding
    )


def _scope(root: Path, state: dict[str, Any]) -> tuple[str, set[str]]:
    identity = work_item_identity_from_snapshot(root, state)
    item = identity.work_item_id
    if not identity.valid or not item:
        raise ToolDeniedError("未核实本宿主的当前工作项，请在原宿主确认工作项或恢复流程")
    prefix = identity.artifact_prefix
    summary = detect_pipeline_summary(root)
    stage, mode = summary["current_stage_canonical_id"], summary["flow_variant"]
    status = summary["workflow_status"]
    if (
        summary["workflow_health"]["status"] != "ok"
        or summary["artifact_prefix"] != prefix
        or summary["active_change_id"] != identity.active_change_id
    ):
        raise ToolDeniedError("工作项或阶段状态不一致")
    docs = summary["docs_gate"]
    preview = summary["preview_gate"]
    policy = "wait"
    suffixes: tuple[str, ...] = ()
    if status == "waiting_baseline_confirmation":
        if summary["baseline_governance"]["baseline_state"] == "revision_requested":
            suffixes = BASELINE_SUFFIXES
    elif status == "waiting_docs_confirmation":
        if _revision_matches(docs):
            suffixes = DOC_SUFFIXES
    elif status == "waiting_preview_confirmation":
        if _revision_matches(preview):
            suffixes = ("uiux.md", "ui-contract.json")
    elif status == "waiting_architecture_revision":
        suffixes = ("architecture.md",)
    elif status == "waiting_ui_revision":
        suffixes = ("uiux.md", "ui-contract.json")
    elif status.startswith("waiting_") and status != "waiting_quality_revision":
        return "wait", set()
    elif stage == "spec":
        require_spec_work_item_binding(root, item)
        return "spec", {item}
    else:
        policy, suffixes = stage_write_scope(
            root,
            stage=stage,
            mode=mode,
            status=status,
            fresh_draft=not identity.active_change_id
            and not docs.get("confirmed_artifact_binding"),
            docs_complete=docs["core_complete"],
        )
        if policy in {"frontend", "implement"}:
            require_bound_work_item(root, item, action="native tool")
            if not identity.legacy and (
                not state.get("document_binding_digest")
                or state["document_binding_digest"] != docs["artifact_binding"].get("digest")
            ):
                raise ToolDeniedError("当前规格与已确认的文档版本不一致，请先重新对齐规格")
            if not summary["artifacts"]["spec"] or not docs["confirmed"]:
                raise ToolDeniedError("当前工作项缺少已确认文档或执行规格")
    return policy, {f"output/{prefix}-{name}" for name in suffixes}


def _writable(target: str, policy: str, artifacts: set[str]) -> bool:
    if policy in {"draft", "wait"}:
        return target in artifacts
    parts = target.lower().split("/")
    if policy not in {"frontend", "implement"} or _PROTECTED.intersection(parts):
        return False
    frontend = target.startswith(("frontend/", "output/frontend/"))
    if policy == "frontend":
        return (
            frontend
            and not any(p.startswith(".") for p in parts)
            and Path(target).suffix.lower() in _FRONTEND
        )
    return parts[0] != "output" or frontend


def _check_patch_debt(root: Path, payload: dict[str, Any]) -> None:
    from ..policy.manager import PipelinePolicyManager

    policy = PipelinePolicyManager(root).load()
    if policy.edit_check_policy != "enforce":
        return
    tracker = EditDebtTracker(root)
    state = tracker.load()
    targets = {tracker.normalize_rel_path(p) for p in edit_targets(root, payload)} - {""}
    pending = set(state.pending_files)
    if targets and (
        state.integrity_error
        or (targets - pending and len(targets | pending) > policy.max_unverified_files)
    ):
        raise ToolDeniedError("补丁将超过待验证文件上限或记录损坏，请先核对验证结果")


def check_tool(root: Path, payload: dict[str, Any], *, host: str = "") -> None:
    """Raise on denied operations. Never create an item or manufacture confirmation."""
    name = payload.get("tool_name")
    args = payload.get("tool_input")
    if not isinstance(name, str) or not name or not isinstance(args, dict):
        raise ToolDeniedError("工具事件不完整")
    if name == "Skill" and args.get("skill") in {"fundev", "fundev-jam"}:
        return
    if name in _READ_TOOLS:
        return
    command = str(args.get("command") or "").strip() if name in _SHELL else ""
    if command and _read_command(command):
        return
    if host and (root / ".fundev/install-manifest.json").is_file():
        from ..project_policy import describe_policy

        project_policy = describe_policy(root, host)
        if project_policy["source"] == "project":
            if project_policy["reason"] in ("strict_idle", "recovery"):
                raise ToolDeniedError("项目已启用强制管理或需要恢复，请先核对当前工作项")
            if project_policy["decision"] == "host" and (
                project_policy["lifecycle"] == "ended" or project_policy["mode"] == "off"
            ):
                return
    store = StateStore(root)
    ensure_plain_path(store.workflow_path)
    health = store.workflow_health()["status"]
    if name == "apply_patch":
        _check_patch_debt(root, payload)
    if health == "missing":
        return
    if health != "ok":
        raise ToolDeniedError("工作流状态损坏或缺失，请先恢复")
    state = store.load_workflow()
    if type(state.get("revision")) is not int or state["revision"] < 1:
        raise ToolDeniedError("工作流版本无效，请先核对 Core 状态")
    if state.get("status") in {"closed", "archived", "completed"} and not state.get("dsh_binding"):
        return
    if "dsh_binding" in state or payload.get("agent_id") or payload.get("agent_type"):
        raise ToolDeniedError("原生 DSH 任务或子会话不能继承本地写入授权")
    if state.get("read_only") or payload.get("permission_mode") == "plan":
        raise ToolDeniedError("当前会话只读")
    policy, artifacts = _scope(root, state)
    if store.load_workflow() != state:
        raise ToolDeniedError("检查期间工作项发生变化，请重新核对")
    if name in _SHELL:
        if _working_directory(root, payload) != root:
            raise ToolDeniedError("受管命令需要在项目根目录执行")
        if policy == "spec" and any(_spec_command(item, command) for item in artifacts):
            return
        if policy in {"frontend", "implement"} and command in {
            "npm test",
            "npm run build",
            "npm run lint",
            "npm run dev",
            "npm run preview",
            "pnpm test",
            "pnpm build",
            "pnpm lint",
            "pnpm dev",
            "fundev enforce validate",
        }:
            return
        if policy == "implement" and command in {
            "pytest",
            "pytest -q",
            "python -m pytest",
            "python -m pytest -q",
            "ruff check .",
            "fundev quality",
            "fundev release readiness",
            "fundev release proof-pack",
        }:
            return
        raise ToolDeniedError("当前阶段未授权该命令，请使用受限检查或由操作者单独执行")
    if name not in {"Write", "Edit", "MultiEdit", "NotebookEdit", "apply_patch"}:
        raise ToolDeniedError("无法核实该工具的写入范围")
    item = state.get("active_change_id")
    for target in edit_targets(root, payload):
        if policy in {"frontend", "implement"} and item:
            # Permit bounded updates to the current Spec, never approvals or evidence.
            if re.fullmatch(
                rf"\.fundev/changes/{re.escape(item)}/(?:proposal|tasks|plan|checklist|specs/[\w.-]+/spec)\.md",
                target,
            ):
                continue
        if not _writable(target, policy, artifacts):
            raise ToolDeniedError("目标超出当前阶段的写入范围，请先核对文档、规格和预览确认")
