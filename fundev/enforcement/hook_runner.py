"""通用宿主 Hook 事件运行器。

面向 Claude Code / Codex CLI / Cursor / Gemini CLI / OpenCode 的统一轻量 CLI 桥接：
- ``pre-edit``: 在写入/编辑源码前检查 Edit-Debt 策略（``off | advise | enforce``）；
- ``post-edit``: 在编辑后记录待验证文件并在每 N 步输出防漂移提醒；
- ``pre-bash`` / ``post-bash``: 兼容宿主通知，但不将通知用作执行或清除凭证；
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
    """Recognize simple verification commands for notification wording only.

    Neither these names nor their arguments establish execution or coverage.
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


def _desktop_event(host: str, payload: dict[str, Any]) -> dict[str, Any]:
    """Translate vendor aliases without turning ambiguous inputs into authorization."""
    event = dict(payload)
    if host == "zcode":
        for target, alias in (
            ("tool_name", "toolName"),
            ("tool_input", "toolInput"),
            ("agent_type", "agentName"),
            ("agent_id", "agentId"),
            ("permission_mode", "mode"),
            ("tool_response", "toolResponse"),
        ):
            if alias in event:
                if target in event and event[target] != event[alias]:
                    raise ValueError("conflicting hook fields")
                event[target] = event[alias]
    if event.get("agent_type") in ({"cli"} if host == "workbuddy" else {"main"}):
        # Both products can name the main agent. Keep child IDs and all other roles.
        event.pop("agent_type")
    data = event.get("tool_input")
    if isinstance(data, dict):
        data = dict(data)
        if event.get("tool_name") == "ApplyPatch":
            event["tool_name"] = "apply_patch"
            if "patch_text" in data:
                if "command" in data and data["command"] != data["patch_text"]:
                    raise ValueError("conflicting patch fields")
                data["command"] = data["patch_text"]
        if "filePath" in data:
            if "file_path" in data and data["file_path"] != data["filePath"]:
                raise ValueError("conflicting path fields")
            data["file_path"] = data["filePath"]
        event["tool_input"] = data
    return event


def run_hook_event(
    project_dir: Path,
    *,
    event: str,
    host: str = "",
    tool_name: str = "",
    file_path: str = "",
    command: str = "",
    exit_code: int | None = None,
    payload: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """执行一次宿主 Hook 事件并返回结构化决策与提示文本。"""
    root = Path(project_dir).resolve()
    if host in {"workbuddy", "zcode"}:
        try:
            payload = _desktop_event(host, payload or {})
        except (ValueError, TypeError):
            return {
                "event": event,
                "exit_code": 2 if event == "pre-tool" else 0,
                "output": "Fundev: 宿主事件字段冲突",
                "details": {"action": "unknown"},
            }
    if event == "pre-tool":
        from .native_gate import ToolDeniedError, check_tool

        try:
            check_tool(root, payload or {}, host=host)
            if (
                host in {"workbuddy", "zcode"}
                and payload
                and payload.get("tool_name")
                in {
                    "Write",
                    "Edit",
                    "MultiEdit",
                    "NotebookEdit",
                }
            ):
                from .native_gate import edit_targets

                target = edit_targets(root, payload)[0]
                return {**run_hook_event(root, event="pre-edit", file_path=target), "event": event}
        except Exception as exc:
            # Never echo tool input, exception payloads or secret values to the model.
            reason = (
                str(exc) if isinstance(exc, ToolDeniedError) else "无法核实工作项、阶段或工具参数"
            )
            return {
                "event": event,
                "exit_code": 2,
                "output": f"Fundev: {reason}",
                "details": {"action": "block"},
            }
        return {"event": event, "exit_code": 0, "output": "", "details": {"action": "allow"}}

    if event == "post-edit" and payload and payload.get("tool_name") == "apply_patch":
        from .native_gate import edit_targets

        try:
            targets = edit_targets(root, payload)
        except (OSError, KeyError, ValueError, TypeError, AttributeError):
            return {
                "event": event,
                "exit_code": 0,
                "output": "Fundev: 无法核对补丁路径",
                "details": {"action": "unknown"},
            }
        response = payload.get("tool_response")
        if (
            payload.get("is_error")
            or payload.get("interrupted")
            or isinstance(response, dict)
            and (response.get("is_error") or response.get("interrupted"))
        ):
            return {"event": event, "exit_code": 0, "output": "", "details": {"recorded": False}}
        results = [
            run_hook_event(root, event=event, file_path=target, tool_name="apply_patch")
            for target in targets
        ]
        return next((r for r in results if r["exit_code"]), results[-1])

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
        # A host notification does not observe the Core-owned test process.
        # Even a real successful command cannot establish source-file coverage here.
        notify = event == "post-bash" and is_verification_command(resolved_cmd)
        return {
            "event": event,
            "exit_code": 0,
            "output": (
                "普通工具通知不作为验证证明，待验证项未清除。"
                "请在允许测试的阶段显式运行限定验证。"
                if notify
                else ""
            ),
            "details": {
                "cleared": False,
                "command": resolved_cmd,
                "exit_code": resolved_exit,
                "notification_only": True,
            },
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
    parser = argparse.ArgumentParser(description="Fundev multi-host hook runner")
    parser.add_argument(
        "--event",
        required=True,
        choices=["pre-tool", "pre-edit", "post-edit", "pre-bash", "post-bash", "session-compact"],
    )
    parser.add_argument("--host", choices=["workbuddy", "zcode"])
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
        host=args.host or "",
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
