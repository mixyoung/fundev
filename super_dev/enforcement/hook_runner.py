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
import sys
from pathlib import Path
from typing import Any

from ..policy.manager import PipelinePolicyManager
from .edit_debt import EditDebtTracker, build_drift_reminder

_VERIFY_CMD_RE = re.compile(
    r"(?:\bpytest\b|\bvitest\b|\bjest\b|\bcargo\s+test\b|\bgo\s+test\b|"
    r"\bruff\s+check\b|\bmypy\b|\btsc\b.*--noEmit|"
    r"\b(?:npm|pnpm|yarn)\s+(?:test|run\s+(?:test|build|lint|typecheck))\b|"
    r"\bsuper-dev\s+(?:quality|enforce\s+validate|release)\b)",
    re.IGNORECASE,
)


def is_verification_command(command: str) -> bool:
    """判断终端命令是否为可消除编辑债务的验证命令。"""
    return bool(_VERIFY_CMD_RE.search(str(command or "").strip()))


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
        else tool_response.get("exit_code", payload.get("exit_code", 0))
    )
    is_error = bool(tool_response.get("is_error") or payload.get("is_error"))
    try:
        exit_code = int(raw_exit) if raw_exit is not None else 0
    except (TypeError, ValueError):
        exit_code = 1 if is_error else 0
    if is_error and exit_code == 0:
        exit_code = 1
    return {
        "tool_name": str(payload.get("tool_name") or "").strip(),
        "file_path": file_path,
        "command": command,
        "exit_code": exit_code,
    }


def run_hook_event(
    project_dir: Path,
    *,
    event: str,
    tool_name: str = "",
    file_path: str = "",
    command: str = "",
    exit_code: int = 0,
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

    if event == "post-bash":
        if resolved_exit == 0 and is_verification_command(resolved_cmd):
            cleared_state = tracker.clear_debt(command=resolved_cmd)
            return {
                "event": "post-bash",
                "exit_code": 0,
                "output": f"[Super Dev Edit-Debt] 验证命令通过，已清零编辑债务（{resolved_cmd[:80]}）。",
                "details": {"cleared": True, "state": cleared_state.to_dict()},
            }
        return {
            "event": "post-bash",
            "exit_code": 0,
            "output": "",
            "details": {"cleared": False, "command": resolved_cmd, "exit_code": resolved_exit},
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
        choices=["pre-edit", "post-edit", "post-bash", "session-compact"],
    )
    parser.add_argument("--project-dir", default=".", help="Project root directory")
    parser.add_argument("--tool", default="", help="Host tool name")
    parser.add_argument("--file", dest="file_path", default="", help="Target file path")
    parser.add_argument("--command", default="", help="Executed command")
    parser.add_argument("--exit-code", type=int, default=0, help="Command exit status")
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
