"""通用宿主 Hook 事件运行器。

面向 Claude Code / Codex CLI / Cursor / Gemini CLI / OpenCode 的统一轻量 CLI 桥接：
- ``pre-edit``: 在写入/编辑源码前检查 Edit-Debt 策略（``off | advise | enforce``）；
- ``post-edit``: 在编辑后记录待验证文件并在每 N 步输出防漂移提醒；
- ``post-bash``: 在测试/构建/lint/quality 命令成功退出后自动清零编辑债务；
- ``session-compact``: 在上下文压缩/恢复后输出 <=800 tokens 的紧凑重定位卡片。
"""

from __future__ import annotations

import argparse
import json
import re
import shlex
import sys
from pathlib import Path
from typing import Any

from ..policy.manager import PipelinePolicyManager
from .edit_debt import EditDebtTracker, build_drift_reminder


def _verification_scope(command: str) -> tuple[str, list[str]] | None:
    """Accept only bounded simple invocations with known coverage semantics.

    Other commands may still run normally, but are not proof of cleared debt.
    """
    if re.search(r"[;&|<>`$\n\r()]", command):
        return None
    try:
        args = shlex.split(command)
    except ValueError:
        return None
    if not args:
        return None
    executable = Path(args[0].replace("\\", "/")).stem.lower()
    if executable.startswith("python") and args[1:2] == ["-m"]:
        args = args[2:]
        if not args:
            return None
        executable = args[0]
    if executable == "pytest" and all(
        a in {"-q", "-v", "-vv", "--disable-warnings"} for a in args[1:]
    ):
        return "pytest", ["."]
    if executable == "ruff" and args[1:2] == ["check"]:
        targets = [a for a in args[2:] if a != "--no-cache"] or ["."]
        if all(not a.startswith("-") and not any(c in a for c in "*?{}") for a in targets):
            return "ruff", targets
    return None


def is_verification_command(command: str) -> bool:
    return _verification_scope(command) is not None


def _extract_payload_fields(payload: dict[str, Any]) -> dict[str, Any]:
    raw_input = payload.get("tool_input")
    tool_input: dict[str, Any] = raw_input if isinstance(raw_input, dict) else {}
    raw_response = payload.get("tool_response")
    tool_response: dict[str, Any] = raw_response if isinstance(raw_response, dict) else {}
    file_path = str(
        tool_input.get("file_path")
        or tool_input.get("path")
        or tool_input.get("TargetFile")
        or payload.get("file_path")
        or ""
    ).strip()
    command = str(
        tool_input.get("command") or tool_input.get("CommandLine") or payload.get("command") or ""
    ).strip()
    raw_exit = (
        tool_response.get("exitCode")
        if "exitCode" in tool_response
        else tool_response.get("exit_code", payload.get("exit_code"))
    )
    is_error = bool(
        tool_response.get("is_error")
        or payload.get("is_error")
        or tool_response.get("interrupted")
        or payload.get("interrupted")
    )
    exit_code = raw_exit if type(raw_exit) is int else None
    if is_error:
        exit_code = None
    return {
        "tool_name": str(payload.get("tool_name") or "").strip(),
        "file_path": file_path,
        "command": command,
        "exit_code": exit_code,
        "tool_use_id": str(payload.get("tool_use_id") or ""),
        "stdout": str(tool_response.get("stdout") or ""),
        "interrupted": is_error,
    }


def _verification_event(
    root: Path,
    tracker: EditDebtTracker,
    event: str,
    command: str,
    parsed: dict[str, Any],
    exit_code: int | None,
) -> bool:
    from ..artifact_utils import resolve_work_item_identity
    from ..extensions.evidence import build_candidate_identity
    from ..state_store import StateStore

    scope = _verification_scope(command)
    call_id = parsed["tool_use_id"]
    if not scope or not call_id:
        return False
    identity = resolve_work_item_identity(root)
    if not identity.valid or not identity.work_item_id:
        return False
    candidate = build_candidate_identity(root).candidate_digest
    tool, targets = scope
    with StateStore(root).exclusive_commit():
        state = tracker.load()
        if state.integrity_error:
            return False
        if event == "pre-bash":
            state.pending_verifications[call_id] = {
                "command": command,
                "candidate_digest": candidate,
                "work_item_id": identity.work_item_id,
                "total_edits": state.total_edits,
            }
            state.pending_verifications = dict(list(state.pending_verifications.items())[-20:])
            tracker.save(state)
            return False
        receipt = state.pending_verifications.pop(call_id, None)
        tracker.save(state)
        if not isinstance(receipt, dict) or any(
            (
                exit_code != 0,
                parsed["interrupted"],
                receipt.get("command") != command,
                receipt.get("candidate_digest") != candidate,
                receipt.get("work_item_id") != identity.work_item_id,
                receipt.get("total_edits") != state.total_edits,
            )
        ):
            return False
        stdout = parsed["stdout"]
        if tool == "pytest" and not re.search(r"\b[1-9]\d* passed\b", stdout):
            return False
        if tool == "ruff" and "All checks passed!" not in stdout:
            return False
        covered: list[str] = []
        full_project = False
        for target in targets:
            path = (root / target).resolve()
            if not path.is_relative_to(root) or not path.exists():
                return False
            full_project |= path == root
            covered.extend(
                p
                for p in state.pending_files
                if (root / p) == path or (path.is_dir() and (root / p).is_relative_to(path))
            )
        if not covered:
            return False
        state = tracker._clear_debt(command=command, files=covered)
        state.last_verification = {
            **receipt,
            "full_project": full_project,
            "files": sorted(set(covered)),
        }
        tracker.save(state)
        return True


def run_hook_event(
    project_dir: Path,
    *,
    event: str,
    tool_name: str = "",
    file_path: str = "",
    command: str = "",
    exit_code: int | None = None,
    payload: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """执行一次宿主 Hook 事件并返回结构化决策与提示文本。"""
    root = Path(project_dir).resolve()
    parsed = _extract_payload_fields(payload or {})
    resolved_tool = tool_name or parsed["tool_name"] or "Edit"
    resolved_file = file_path or parsed["file_path"]
    resolved_cmd = command or parsed["command"]
    resolved_exit = exit_code if command else parsed["exit_code"]

    tracker = EditDebtTracker(root)
    policy = PipelinePolicyManager(root).load()

    if event == "pre-edit":
        decision = tracker.evaluate_policy(
            policy_mode=policy.edit_check_policy,
            max_unverified_files=policy.max_unverified_files,
            target_file=resolved_file,
        )
        return {
            "event": "pre-edit",
            "exit_code": 0 if decision["allowed"] else 2,
            "output": decision["message"] if decision["action"] != "allow" else "",
            "details": decision,
        }

    if event == "post-edit":
        recorded = tracker.record_edit(
            resolved_file,
            tool_name=resolved_tool,
            drift_interval=policy.drift_reminder_interval,
        )
        output = ""
        if recorded.get("drift_reminder_due"):
            output = build_drift_reminder(
                root,
                edits_since_verify=int(recorded["edits_since_verify"]),
                pending_files=list(recorded["pending_files"]),
            )
        return {
            "event": "post-edit",
            "exit_code": 0,
            "output": output,
            "details": recorded,
        }

    if event in {"pre-bash", "post-bash"}:
        cleared = _verification_event(root, tracker, event, resolved_cmd, parsed, resolved_exit)
        return {
            "event": event,
            "exit_code": 0,
            "output": "验证回执通过，已清除实际覆盖文件的编辑债务。" if cleared else "",
            "details": {"cleared": cleared, "command": resolved_cmd, "exit_code": resolved_exit},
        }

    if event == "session-compact":
        from ..session.brief import build_compact_reorient_card

        card = build_compact_reorient_card(root, max_tokens=800)
        return {
            "event": "session-compact",
            "exit_code": 0,
            "output": card,
            "details": {"reoriented": True},
        }

    return {
        "event": event,
        "exit_code": 0,
        "output": "",
        "details": {"ignored": True},
    }


def _read_stdin_json() -> dict[str, Any]:
    try:
        if sys.stdin is None or sys.stdin.isatty():
            return {}
        raw = sys.stdin.read().strip()
        if not raw:
            return {}
        data = json.loads(raw)
        return data if isinstance(data, dict) else {}
    except Exception:
        return {}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Super Dev multi-host hook runner")
    parser.add_argument(
        "--event",
        required=True,
        choices=["pre-edit", "post-edit", "pre-bash", "post-bash", "session-compact"],
    )
    parser.add_argument("--project-dir", default=".", help="Project root directory")
    parser.add_argument("--tool", default="", help="Host tool name")
    parser.add_argument("--file", dest="file_path", default="", help="Target file path")
    parser.add_argument("--command", default="", help="Executed command")
    parser.add_argument("--exit-code", type=int, default=None, help="Command exit status")
    parser.add_argument("--json", action="store_true", help="Output structured JSON")
    args = parser.parse_args(argv)

    payload = _read_stdin_json()
    result = run_hook_event(
        Path(args.project_dir),
        event=args.event,
        tool_name=args.tool,
        file_path=args.file_path,
        command=args.command,
        exit_code=args.exit_code,
        payload=payload,
    )
    if args.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    elif result.get("output"):
        stream = sys.stderr if int(result.get("exit_code", 0)) != 0 else sys.stdout
        print(result["output"], file=stream)
    return int(result.get("exit_code", 0))


if __name__ == "__main__":
    raise SystemExit(main())
