"""
宿主侧 hooks 配置器 — 为 AI coding host 生成和安装执行 hooks。

支持的宿主:
- claude-code: 通过 .claude/settings.local.json 的 hooks 配置
- codex / codex-cli: 通过 .codex/hooks.json 的 hooks 配置
- workbuddy: .workbuddy/settings.local.json
- zcode: .zcode/config.json 的 hooks.events，用户在宿主审核
- cursor: 通过 .cursor/hooks.json 的 hooks 配置
- gemini-cli: 通过 .gemini/settings.json 的 hooks 配置
- opencode: 通过 .opencode/fundev-hooks.json 的 hooks 配置
"""

from __future__ import annotations

import hashlib
import json
import shlex
import sys
from pathlib import Path
from typing import Any


class HostHooksConfigurator:
    """为 AI coding host 生成和安装执行 hooks。"""

    NATIVE_HOSTS = ("claude-code", "codex", "codex-cli", "workbuddy", "zcode")
    SUPPORTED_HOSTS = (*NATIVE_HOSTS, "cursor", "gemini-cli", "opencode")
    HOST_HOOK_PATHS: dict[str, tuple[str, str]] = {
        "claude-code": (".claude", "settings.local.json"),
        "codex": (".codex", "hooks.json"),
        "workbuddy": (".workbuddy", "settings.local.json"),
        "zcode": (".zcode", "config.json"),
        "codex-cli": (".codex", "hooks.json"),
        "cursor": (".cursor", "hooks.json"),
        "gemini-cli": (".gemini", "settings.json"),
        "opencode": (".opencode", "fundev-hooks.json"),
    }
    SENSITIVE_READ_MATCHER = (
        "Read|Grep|Glob|LS|mcp__acp__Read|mcp__acp__Grep|mcp__acp__Glob|mcp__acp__LS"
    )

    def __init__(self, project_dir: Path):
        self.project_dir = Path(project_dir).absolute()

    # ------------------------------------------------------------------
    # public API
    # ------------------------------------------------------------------

    def generate_hooks_config(self, host: str = "claude-code") -> dict[str, Any]:
        """生成宿主 hooks 配置。"""
        if host == "claude-code":
            hooks = self._claude_code_hooks()
            hooks["PreToolUse"].append(
                {"matcher": "", "hooks": [self._native_hook("pre-tool", host)]}
            )
            return hooks
        if host in {"workbuddy", "zcode"}:
            return {
                "PreToolUse": [
                    {
                        "matcher": "*" if host == "zcode" else ".*",
                        "hooks": [self._native_hook("pre-tool", host)],
                    }
                ],
                "PostToolUse": [
                    {
                        "matcher": "Write|Edit|ApplyPatch|MultiEdit",
                        "hooks": [self._native_hook("post-edit", host)],
                    },
                    {"matcher": "Bash", "hooks": [self._native_hook("post-bash", host)]},
                ],
            }
        if host in {"codex", "codex-cli"}:
            return {
                "PreToolUse": [{"matcher": "", "hooks": [self._native_hook("pre-tool", host)]}],
                "PostToolUse": [
                    {"matcher": "^apply_patch$", "hooks": [self._native_hook("post-edit", host)]},
                    {"matcher": "^Bash$", "hooks": [self._native_hook("post-bash", host)]},
                ],
                "SessionStart": [
                    {"matcher": "resume", "hooks": [self._native_hook("session-compact", host)]}
                ],
                "PostCompact": [{"hooks": [self._native_hook("session-compact", host)]}],
            }
        if host in self.SUPPORTED_HOSTS:
            return self._generic_host_hooks(host)
        return {}

    def install_hooks(self, host: str = "claude-code") -> Path:
        """安装 hooks 到宿主配置文件。"""
        if host in self.NATIVE_HOSTS:
            return self._update_native(host, remove=False)
        if host in self.SUPPORTED_HOSTS:
            return self._install_generic_host_hooks(host)
        raise ValueError(f"Unsupported host: {host}")

    def generate_validation_script(self) -> Path:
        """生成 scripts/validate-fundev.sh 验证脚本。

        Delegates to ValidationScriptGenerator for the actual content.

        Returns:
            Path to the generated script.
        """
        from .validation import ValidationScriptGenerator

        generator = ValidationScriptGenerator()
        return generator.generate(self.project_dir)

    def generate_pre_code_checklist(self, frontend: str = "", backend: str = "") -> Path:
        """生成 .fundev/PRE_CODE_CHECKLIST.md。

        Delegates to PreCodeGate for the actual content.

        Returns:
            Path to the generated checklist.
        """
        from .pre_code_gate import PreCodeGate

        gate = PreCodeGate()
        return gate.generate_checklist(self.project_dir, frontend=frontend, backend=backend)

    def settings_path(self, host: str) -> Path:
        path = self.project_dir.joinpath(*self.HOST_HOOK_PATHS[host])
        alternate = self.project_dir / "zcode.json"
        if host == "zcode" and alternate.is_file() and not path.exists():
            return alternate
        return path

    def get_status(self, host: str = "claude-code") -> dict[str, Any]:
        """返回当前 enforcement 状态摘要。"""
        status: dict[str, Any] = {
            "host": host,
            "hooks_installed": False,
            "validation_script_exists": False,
            "pre_code_checklist_exists": False,
        }
        try:
            if host in self.HOST_HOOK_PATHS:
                settings_path = self.settings_path(host)
                if settings_path.exists():
                    from ..user_directories import ensure_plain_path

                    ensure_plain_path(settings_path)
                    data = json.loads(settings_path.read_text(encoding="utf-8-sig"))
                    hooks = data.get("hooks", {})
                    if host == "zcode":
                        hooks = hooks.get("events", {}) if hooks.get("enabled") is True else {}
                    if host in self.NATIVE_HOSTS:
                        expected = self.generate_hooks_config(host)
                        status["hooks_installed"] = not data.get("disableAllHooks") and all(
                            any(
                                set(row) <= {"matcher", "hooks"}
                                and row.get("matcher", "") == needed.get("matcher", "")
                                and handler in row.get("hooks", [])
                                for row in hooks.get(event, [])
                            )
                            for event, groups in expected.items()
                            for needed in groups
                            for handler in needed["hooks"]
                        )
                    else:
                        status["hooks_installed"] = bool(hooks.get("PreToolUse"))
            status["validation_script_exists"] = (
                self.project_dir / "scripts" / "validate-fundev.sh"
            ).exists()
            status["pre_code_checklist_exists"] = (
                self.project_dir / ".fundev" / "PRE_CODE_CHECKLIST.md"
            ).exists()
        except (OSError, ValueError, TypeError, AttributeError) as exc:
            status["error"] = str(exc)
        if host in self.NATIVE_HOSTS:
            status["runtime_status"] = "unverified"
            status["settings_path"] = str(self.settings_path(host))
            if host == "zcode":
                status["trust"] = "请在 ZCode 设置 → 钩子核对工作区信任状态"
        return status

    # ------------------------------------------------------------------
    # Claude Code hooks
    # ------------------------------------------------------------------

    def _claude_code_hooks(self) -> dict[str, Any]:
        """Generate hooks config dict for Claude Code settings.local.json."""
        emoji_check_cmd = (
            'python3 -c "'
            "import sys,re,json; "
            "c=sys.stdin.read(); d=json.loads(c); "
            "ti=d.get('tool_input',{}); "
            "p=ti.get('file_path',''); "
            "ext=p.rsplit('.',1)[-1] if '.' in p else ''; "
            "content=ti.get('content','') or ti.get('new_string','') or ''; "
            "found=re.findall("
            "r'[\\u2600-\\u27BF\\U0001F300-\\U0001FAFF]', content) "
            "if ext in ('tsx','ts','jsx','js','vue','svelte') else []; "
            "unique=list(dict.fromkeys(found))[:5]; "
            "print(json.dumps("
            "{'decision':'block',"
            "'reason':'Fundev: emoji ' + ' '.join(unique) + "
            "' found in .' + ext + ' file — use icon library instead'}"
            ' if unique else {}))"'
        )

        bash_remind_cmd = (
            'python3 -c "'
            "import sys,json; d=json.loads(sys.stdin.read()); "
            "cmd=d.get('tool_input',{}).get('command',''); "
            "print(json.dumps("
            "{'notify':'Fundev: confirm output matches architecture docs'}"
            " if 'npm run' in cmd or 'pytest' in cmd else {}))\""
        )

        secret_read_guard_cmd = """python3 -c "$(cat <<'PY'
import fnmatch
import json
import os
import sys

data = json.loads(sys.stdin.read())
tool_input = data.get("tool_input", {})
if not isinstance(tool_input, dict):
    tool_input = {}

values: list[str] = []
for key in ("file_path", "path", "directory", "cwd", "pattern", "glob"):
    value = tool_input.get(key)
    if value:
        values.append(str(value))

for key in ("paths", "file_paths"):
    value = tool_input.get(key)
    if isinstance(value, list):
        values.extend(str(item) for item in value if item)

home = os.path.expanduser("~").replace("\\\\", "/").rstrip("/")
safe_suffixes = (".example", ".sample", ".template", ".dist", ".md")
sensitive_rules = (
    f"{home}/.ssh/*",
    f"{home}/.aws/*",
    f"{home}/.kube/*",
    f"{home}/.gnupg/*",
    f"{home}/.docker/*",
    f"{home}/.config/gcloud/*",
    f"{home}/.config/gh/*",
    f"{home}/.config/sops/*",
    f"{home}/.npmrc",
    f"{home}/.pypirc",
    f"{home}/.netrc",
    f"{home}/.git-credentials",
    f"{home}/.codex/auth.json",
    f"{home}/.claude.json",
    "*/.env",
    "*/.env.*",
    "*/.envrc",
    "*/secrets/*",
    "*/credentials/*",
    "*/id_rsa",
    "*/id_dsa",
    "*/id_ecdsa",
    "*/id_ed25519",
    "*.pem",
    "*.p12",
    "*.pfx",
    "*.key",
    "*/auth.json",
    "*/credentials.json",
)
config_like_secret_dirs = ("/.aws/", "/.kube/", "/.docker/", "/.config/gcloud/", "/.config/sops/")

matched: list[str] = []
for raw in values:
    candidate = os.path.expanduser(str(raw)).replace("\\\\", "/").rstrip("/")
    base = os.path.basename(candidate).lower()
    if not candidate or candidate.lower().endswith(safe_suffixes):
        continue
    if any(fnmatch.fnmatch(candidate, rule) for rule in sensitive_rules):
        matched.append(candidate)
        continue
    if base in {"credentials", "config", "config.json"} and any(
        segment in candidate.lower() for segment in config_like_secret_dirs
    ):
        matched.append(candidate)

matched = list(dict.fromkeys(matched))[:3]
if matched:
    print(
        json.dumps(
            {
                "decision": "block",
                "reason": "Fundev: blocked read/glob/grep on sensitive secret location(s): "
                + ", ".join(matched),
            }
        )
    )
else:
    print("{}")
PY
)" """

        bash_secret_guard_cmd = """python3 -c "$(cat <<'PY'
import json
import re
import sys

data = json.loads(sys.stdin.read())
tool_input = data.get("tool_input", {})
if not isinstance(tool_input, dict):
    tool_input = {}

command = str(tool_input.get("command", "") or "")
lower = command.lower().replace("\\\\", "/")
read_op = re.search(r"(^|[;&|()\\s])(cat|less|more|head|tail|grep|rg|sed|awk|find|ls|tree|bat|nl)\\b", lower)
transform_op = re.search(
    r"(^|[;&|()\\s])(cp|mv|tar|zip|unzip|gzip|base64|xxd|openssl|scp|rsync)\\b",
    lower,
)
env_secret_op = re.search(
    r"(^|[;&|()\\s])(printenv|env|echo|export|python|python3|node|ruby|perl|curl|wget|nc|ncat|ssh|scp|rsync)\\b",
    lower,
)
sensitive_markers = (
    "~/.ssh",
    "/.ssh/",
    "~/.aws",
    "/.aws/",
    "~/.kube",
    "/.kube/",
    "~/.docker",
    "/.docker/",
    "~/.gnupg",
    "/.gnupg/",
    "~/.config/gcloud",
    "/.config/gcloud/",
    "~/.config/sops",
    "/.config/sops/",
    ".npmrc",
    ".pypirc",
    ".netrc",
    ".git-credentials",
    ".codex/auth.json",
    ".claude.json",
    "/.env",
    " secrets/",
    " credentials/",
    "id_rsa",
    "id_dsa",
    "id_ecdsa",
    "id_ed25519",
    ".pem",
    ".p12",
    ".pfx",
    ".key",
    "auth.json",
    "credentials.json",
)
env_secret_markers = (
    "openai_api_key",
    "anthropic_api_key",
    "gemini_api_key",
    "google_api_key",
    "google_application_credentials",
    "azure_openai_api_key",
    "aws_access_key_id",
    "aws_secret_access_key",
    "aws_session_token",
    "gh_token",
    "github_token",
    "gitlab_token",
    "slack_bot_token",
    "notion_api_key",
    "linear_api_key",
    "figma_api_key",
    "huggingface_token",
    "hf_token",
    "sentry_auth_token",
    "vercel_token",
    "cloudflare_api_token",
    "tavily_api_key",
)
matched = [marker for marker in sensitive_markers if marker in lower][:3]
if (read_op or transform_op) and matched:
    print(
        json.dumps(
            {
                "decision": "block",
                "reason": "Fundev: blocked bash command that accesses sensitive secret location(s): "
                + ", ".join(matched),
            }
        )
    )
else:
    env_matches = [marker for marker in env_secret_markers if marker in lower][:3]
    if env_secret_op and env_matches:
        print(
            json.dumps(
                {
                    "decision": "block",
                    "reason": "Fundev: blocked bash command that prints, exports, or transmits sensitive environment variable(s): "
                    + ", ".join(env_matches),
                }
            )
        )
    else:
        print("{}")
PY
)" """

        py_exe = sys.executable or "python3"
        # These generated commands target POSIX shells only, not cmd/PowerShell.
        runner = shlex.join(
            [
                py_exe,
                "-m",
                "fundev.enforcement.hook_runner",
                "--project-dir",
                str(self.project_dir),
            ]
        )
        pre_edit_debt_cmd = f"{runner} --event pre-edit"
        post_edit_debt_cmd = f"{runner} --event post-edit"
        pre_bash_debt_cmd = f"{runner} --event pre-bash"
        post_bash_debt_cmd = f"{runner} --event post-bash"
        compact_reorient_cmd = f"{runner} --event session-compact"

        return {
            "PreToolUse": [
                {
                    "matcher": "Write|Edit",
                    "hooks": [
                        {
                            "type": "command",
                            "command": emoji_check_cmd,
                            "timeout": 5,
                        },
                        {
                            "type": "command",
                            "command": pre_edit_debt_cmd,
                            "timeout": 5,
                        },
                    ],
                },
                {
                    "matcher": self.SENSITIVE_READ_MATCHER,
                    "hooks": [
                        {
                            "type": "command",
                            "command": secret_read_guard_cmd,
                            "shell": "bash",
                            "timeout": 5,
                        }
                    ],
                },
                {
                    "matcher": "Bash",
                    "hooks": [
                        {
                            "type": "command",
                            "command": bash_secret_guard_cmd,
                            "shell": "bash",
                            "timeout": 5,
                        },
                        {"type": "command", "command": pre_bash_debt_cmd, "timeout": 10},
                    ],
                },
            ],
            "PostToolUse": [
                {
                    "matcher": "Bash",
                    "hooks": [
                        {
                            "type": "command",
                            "command": bash_remind_cmd,
                            "timeout": 5,
                        },
                        {
                            "type": "command",
                            "command": post_bash_debt_cmd,
                            "timeout": 5,
                        },
                    ],
                },
                {
                    "matcher": "Write|Edit",
                    "hooks": [
                        {
                            "type": "command",
                            "command": post_edit_debt_cmd,
                            "timeout": 5,
                        }
                    ],
                },
            ],
            "SessionStart": [
                {
                    "matcher": "compact",
                    "hooks": [
                        {
                            "type": "command",
                            "command": compact_reorient_cmd,
                            "timeout": 5,
                        }
                    ],
                }
            ],
        }

    def _generic_host_hooks(self, host: str) -> dict[str, Any]:
        """为 Codex CLI / Cursor / Gemini CLI / OpenCode 生成统一的编辑债务与压缩重定位 hooks。"""
        py_exe = sys.executable or "python3"
        # These generated commands target POSIX shells only, not cmd/PowerShell.
        runner = shlex.join(
            [
                py_exe,
                "-m",
                "fundev.enforcement.hook_runner",
                "--project-dir",
                str(self.project_dir),
            ]
        )
        base = {
            "host": host,
            "PreToolUse": [
                {
                    "matcher": "Bash|run_command|Shell",
                    "hooks": [
                        {"type": "command", "command": f"{runner} --event pre-bash", "timeout": 10}
                    ],
                },
                {
                    "matcher": "Write|Edit|write_to_file|replace_file_content",
                    "hooks": [
                        {
                            "type": "command",
                            "command": f"{runner} --event pre-edit",
                            "timeout": 5,
                        }
                    ],
                },
            ],
            "PostToolUse": [
                {
                    "matcher": "Write|Edit|write_to_file|replace_file_content",
                    "hooks": [
                        {
                            "type": "command",
                            "command": f"{runner} --event post-edit",
                            "timeout": 5,
                        }
                    ],
                },
                {
                    "matcher": "Bash|run_command|Shell",
                    "hooks": [
                        {
                            "type": "command",
                            "command": f"{runner} --event post-bash",
                            "timeout": 5,
                        }
                    ],
                },
            ],
            "SessionStart": [
                {
                    "matcher": "compact",
                    "hooks": [
                        {
                            "type": "command",
                            "command": f"{runner} --event session-compact",
                            "timeout": 5,
                        }
                    ],
                }
            ],
        }
        return base

    def _install_generic_host_hooks(self, host: str) -> Path:
        dir_name, file_name = self.HOST_HOOK_PATHS[host]
        target_dir = self.project_dir / dir_name
        target_dir.mkdir(parents=True, exist_ok=True)
        settings_path = target_dir / file_name

        existing: dict[str, Any] = {}
        if settings_path.exists():
            try:
                existing = json.loads(settings_path.read_text(encoding="utf-8"))
            except (json.JSONDecodeError, OSError):
                existing = {}

        incoming = self._generic_host_hooks(host)
        merged_hooks = self._merge_hooks(
            existing.get("hooks", {}),
            {k: v for k, v in incoming.items() if k != "host"},
        )
        existing["hooks"] = merged_hooks
        settings_path.write_text(
            json.dumps(existing, indent=2, ensure_ascii=False) + "\n",
            encoding="utf-8",
        )
        return settings_path

    def _native_hook(self, event: str, host: str) -> dict[str, Any]:
        argv = [
            sys.executable,
            "-I",
            "-B",
            "-X",
            "utf8",
            "-m",
            "fundev.enforcement.hook_runner",
            "--project-dir",
            str(self.project_dir),
            "--event",
            event,
        ]
        if host in {"workbuddy", "zcode"}:
            argv.extend(["--host", host])
        if host == "zcode":
            process: dict[str, Any] = {
                "type": "process",
                "command": argv[0],
                "args": argv[1:],
                "timeoutMs": 20000,
            }
            if event == "pre-tool":
                process["onError"] = "deny"
            return process
        hook: dict[str, Any] = {"type": "command", "command": shlex.join(argv), "timeout": 20}
        if host == "workbuddy":
            return hook
        if event == "pre-tool":
            hook["onFailure"] = "block"
        if host == "claude-code":
            hook["shell"] = "bash"
        elif sys.platform == "win32":
            # Local Windows Codex starts hooks in PowerShell. The call operator is
            # required for quoted executable paths; literal arguments double single quotes.
            hook["commandWindows"] = "& " + " ".join(
                "'" + part.replace("'", "''") + "'" for part in argv
            )
        return hook

    @staticmethod
    def _signature(event: str, row: dict[str, Any], handler: dict[str, Any]) -> str:
        raw = json.dumps([event, row.get("matcher", ""), handler], sort_keys=True)
        return hashlib.sha256(raw.encode()).hexdigest()

    def validate_config(self, host: str) -> None:
        """Reject damaged or disabled project settings before installing Skills."""
        self._update_native(host, remove=False, check_only=True)

    def _update_native(self, host: str, *, remove: bool, check_only: bool = False) -> Path:
        """Reconcile only handlers this installation added; preserve third-party settings."""
        from ..integrations.managed_content import (
            atomic_write,
            delete_record,
            ownership,
            plain_path,
            save_record,
        )

        path = self.settings_path(host)
        plain_path(path)
        key = "hooks:" + path.relative_to(self.project_dir).as_posix()
        record = ownership(self.project_dir).get(key, {})
        if (
            not isinstance(record, dict)
            or not isinstance(record.get("hosts", []), list)
            or not isinstance(record.get("handlers", []), list)
        ):
            raise ValueError("Hook 归属记录损坏，保留原配置")
        owners = set(record.get("hosts", []))
        if remove and host not in owners:
            return path
        if remove:
            owners.remove(host)
            if owners:
                save_record(self.project_dir, key, {**record, "hosts": sorted(owners)})
                return path
        elif (
            host.startswith("codex")
            and sys.platform == "win32"
            and any(ch in str(self.project_dir) + sys.executable for ch in "\r\n")
        ):
            raise ValueError("Codex Windows Hook 路径含命令解释器保留字符")
        before = path.read_bytes() if path.exists() else None
        data = json.loads(before.decode("utf-8-sig")) if before is not None else {}
        if not isinstance(data, dict) or not isinstance(data.get("hooks", {}), dict):
            raise ValueError(f"Hook 配置无效，保留原文件 {path}")
        if not remove and data.get("disableAllHooks"):
            raise ValueError(f"当前配置已停用 Hook，未改写 {path}")
        added_section = record.get("added_section", "hooks" not in data)
        container = data
        event_key = "hooks"
        if host == "zcode":
            container = data.setdefault("hooks", {})
            event_key = "events"
            if not remove:
                if container.get("enabled", True) is not True or (
                    container.get("events") and "enabled" not in container
                ):
                    raise ValueError("ZCode 钩子已停用或有未启用的处理器，未改变其状态。")
                container["enabled"] = True
        hooks = container.setdefault(event_key, {})
        if not isinstance(hooks, dict):
            raise ValueError("钩子事件配置无效，保留原文件")
        incoming = self.generate_hooks_config(host)
        owned = set(record.get("handlers", []))
        existing: set[str] = set()
        for event in incoming:
            if event not in hooks:
                continue
            groups = hooks[event]
            if not isinstance(groups, list):
                raise ValueError(f"无效的 {event} 配置")
            prior_size = len(groups)
            for row in groups[:]:
                if not isinstance(row, dict) or not isinstance(row.get("hooks"), list):
                    raise ValueError(f"无效的 {event} 处理器")
                handlers = row["hooks"]
                count = len(handlers)
                for handler in handlers[:]:
                    if not isinstance(handler, dict):
                        raise ValueError(f"无效的 {event} 命令")
                    signature = self._signature(event, row, handler)
                    if signature in owned and set(row) <= {"matcher", "hooks"}:
                        handlers.remove(handler)
                    else:
                        existing.add(signature)
                if count and not handlers and set(row) <= {"hooks", "matcher"}:
                    groups.remove(row)
            if prior_size and not groups:
                del hooks[event]
        if check_only:
            return path
        if not remove:
            owners.add(host)
            hooks = container[event_key] = self._merge_hooks(hooks, incoming)
            managed = sorted(
                {
                    self._signature(event, row, handler)
                    for event in incoming
                    for row in hooks[event]
                    for handler in row["hooks"]
                }
                - existing
            )
            record = {
                "hosts": sorted(owners),
                "handlers": managed,
                "created": record.get("created", before is None),
                "added_section": added_section,
            }
        if not hooks:
            container.pop(event_key, None)
            if host == "zcode" and container == {"enabled": True} and added_section:
                data.pop("hooks", None)
        if not remove or before is not None:
            after = (json.dumps(data, indent=2, ensure_ascii=False) + "\n").encode()
            if remove and record.get("created") and not data and path.read_bytes() == before:
                path.unlink()
            elif before != after:
                atomic_write(path, after, expected=before, check_current=True)
        if remove:
            delete_record(self.project_dir, key)
        elif ownership(self.project_dir).get(key) != record:
            save_record(self.project_dir, key, record)
        return path

    def remove_hooks(self, host: str) -> None:
        if host in self.NATIVE_HOSTS:
            self._update_native(host, remove=True)

    @staticmethod
    def _merge_hooks(existing: dict[str, Any], incoming: dict[str, Any]) -> dict[str, Any]:
        """Merge incoming hooks into existing without duplicating.

        Strategy:
        - if matcher does not exist, append the full incoming entry
        - if matcher already exists, merge the nested hooks list and de-duplicate by command
        """
        merged = dict(existing)
        for phase, entries in incoming.items():
            if phase not in merged or not merged[phase]:
                merged[phase] = entries
                continue
            for entry in entries:
                matcher = entry.get("matcher") if isinstance(entry, dict) else None
                matched_entry = next(
                    (
                        existing_entry
                        for existing_entry in merged[phase]
                        if isinstance(existing_entry, dict)
                        and existing_entry.get("matcher") == matcher
                        and set(existing_entry) <= {"matcher", "hooks"}
                    ),
                    None,
                )
                if not matched_entry:
                    merged[phase].append(entry)
                    continue

                existing_hooks = matched_entry.get("hooks")
                incoming_hooks = entry.get("hooks") if isinstance(entry, dict) else None
                if not isinstance(existing_hooks, list) or not isinstance(incoming_hooks, list):
                    continue

                existing_commands = {
                    (
                        str(hook.get("type", "")),
                        str(hook.get("command", "")),
                        json.dumps(hook.get("args"), sort_keys=True),
                    )
                    for hook in existing_hooks
                    if isinstance(hook, dict)
                }
                for hook in incoming_hooks:
                    if not isinstance(hook, dict):
                        continue
                    signature = (
                        str(hook.get("type", "")),
                        str(hook.get("command", "")),
                        json.dumps(hook.get("args"), sort_keys=True),
                    )
                    if signature not in existing_commands:
                        existing_hooks.append(hook)
                        existing_commands.add(signature)
        return merged
