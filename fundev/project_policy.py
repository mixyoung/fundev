"""Project policy shared by CLI, doctor and local host adapters. No writes during inspection."""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path
from typing import Any

from .state_store import StateStore
from .user_directories import ensure_plain_path

DSH = "deepseek-harness"
MODES = {"off", "on_demand", "strict"}
TERMINAL = {"closed", "archived", "completed", "delivered", "released", "cancelled", "aborted"}
MARKERS = ("install-manifest.json", "workflow-state.json", "workflow-history/latest.json")
SESSION_ID = re.compile(r"[A-Za-z0-9_.:-]{1,128}")
ITEM_ID = re.compile(r"dsh-[0-9a-f]{20}")


def _checkout(directory: Path) -> bool:
    """A stray .git file must not cut a protected project in two."""
    marker = directory / ".git"
    try:
        if marker.is_symlink():
            return False
        git = marker
        if marker.is_file():
            if marker.stat().st_size > 4096:
                return False
            pointer = marker.read_text("utf8").strip()
            if not pointer.startswith("gitdir: "):
                return False
            git = (directory / pointer[8:]).resolve()
            # A linked worktree has a reverse pointer. Submodules instead
            # record their working directory in the local core section.
            back = git / "gitdir"
            if back.is_file() and back.stat().st_size <= 4096:
                if (git / back.read_text("utf8").strip()).resolve() != marker:
                    return False
            else:
                config = git / "config"
                if not config.is_file() or config.stat().st_size > 1048576:
                    return False
                section = re.search(r"(?ims)^\s*\[core\]\s*$([^[]*)", config.read_text("utf8"))
                workdir = (
                    re.search(r"(?im)^\s*worktree\s*=\s*(.+)$", section[1]) if section else None
                )
                if not workdir or (git / workdir[1].strip().strip('"')).resolve() != directory:
                    return False
        if not (git / "HEAD").is_file():
            return False
        common = git / "commondir"
        if common.is_file():
            if common.stat().st_size > 4096:
                return False
            git = (git / common.read_text("utf8").strip()).resolve()
        return (git / "objects").is_dir() and (git / "refs").is_dir()
    except (OSError, UnicodeError, RuntimeError, ValueError):
        return False


def project_root(directory: Path, host: str = DSH) -> Path:
    """A nested receipt cannot override the enclosing checkout's protection."""
    current = directory.resolve(strict=True)
    selected = None
    rank = 0
    for parent in (current, *current.parents):
        if parent == parent.parent or parent == Path.home():
            break
        if any((parent / ".fundev" / m).exists() for m in MARKERS):
            policy = describe_policy(parent, host)
            priority = (
                3
                if policy["lifecycle"] in ("active", "recovery")
                else (
                    2
                    if policy["mode"] == "strict"
                    else 1 if policy["source"] != "none" or policy["lifecycle"] == "ended" else 0
                )
            )
            if priority > rank:
                selected, rank = parent, priority
        if _checkout(parent):
            return selected or parent
    return selected or current


def _object(file: Path) -> dict[str, Any]:
    from .integrations.dsh_plugin_snapshot import _read_file

    raw = _read_file(file)
    if raw is None:
        return {}
    value = json.loads(raw)
    if not isinstance(value, dict):
        raise ValueError("项目记录格式错误")
    return value


def _configuration(receipt: dict[str, Any], host: str) -> tuple[str, str, int]:
    targets = receipt.get("targets", {})
    if not isinstance(targets, dict):
        raise ValueError("安装记录无效")
    entry = targets.get(host, {})
    if not isinstance(entry, dict) or not isinstance(entry.get("scopes", {}), dict):
        raise ValueError("安装范围无效")
    if "enforcement" in entry and "project" not in entry.get("scopes", {}):
        raise ValueError("项目策略缺少安装范围")
    if not isinstance(entry.get("scopes", {}).get("project", False), bool):
        raise ValueError("项目安装范围必须是布尔值。")
    if entry.get("scopes", {}).get("project") is not True:
        return "off", "none", 0
    if "enforcement" not in entry:
        return ("strict" if host == DSH else "on_demand"), "legacy_project", 0
    rule = entry["enforcement"]
    if (
        not isinstance(rule, dict)
        or not isinstance(rule.get("mode"), str)
        or rule["mode"] not in MODES
        or type(rule.get("revision")) is not int
        or rule["revision"] < 1
    ):
        raise ValueError("项目管理模式无效")
    return rule["mode"], "project", rule["revision"]


def valid_owner(state: dict[str, Any]) -> bool:
    owner = state.get("dsh_binding")
    item = state.get("work_item_id")
    return (
        isinstance(owner, dict)
        and owner.get("protocol") == "dsh-v1"
        and isinstance(item, str)
        and ITEM_ID.fullmatch(item) is not None
        and owner.get("work_item_id") == item
        and isinstance(owner.get("session_id"), str)
        and SESSION_ID.fullmatch(owner["session_id"]) is not None
    )


def lifecycle(root: Path, state: dict[str, Any], *, enrolled: bool) -> str:
    from .artifact_utils import work_item_identity_from_snapshot
    from .state_store import STATE_STORE_SCHEMA_VERSION

    owner = state.get("dsh_binding")
    if not enrolled and not valid_owner(state):
        if (
            isinstance(owner, dict)
            and owner.get("protocol") == "dsh-v1"
            and state.get("work_item_id")
        ):
            return "recovery"
        return "none"
    if not state:
        return "none"
    if (
        state.get("state_store_schema_version") != STATE_STORE_SCHEMA_VERSION
        or type(state.get("revision")) is not int
        or state["revision"] < 1
        or state.get("flow_variant") not in ("standard", "jam")
        or ("dsh_binding" in state and not valid_owner(state))
    ):
        return "recovery"
    identity = work_item_identity_from_snapshot(root, state)
    if (
        not identity.valid
        or not identity.work_item_id
        or identity.work_item_id != state.get("work_item_id")
    ):
        return "recovery"
    from .workflow_stage_truth import (
        CANONICAL_WORKFLOW_STAGE_CHAIN,
        JAM_WORKFLOW_STAGE_CHAIN,
        canonical_stage_for_engine_phase,
    )

    current = state.get("current_stage")
    stages = (
        JAM_WORKFLOW_STAGE_CHAIN
        if state["flow_variant"] == "jam"
        else CANONICAL_WORKFLOW_STAGE_CHAIN
    )
    if current == "baseline" and state.get("work_mode") in {"evolve", "variant", "patch"}:
        stages = ("baseline", *stages)
    if not isinstance(current, str) or canonical_stage_for_engine_phase(current) not in stages:
        return "recovery"
    # A stale copy must not confer a grant after cancellation or transfer.
    if _object(StateStore(root).latest_path) != state:
        return "recovery"
    if state.get("status") in TERMINAL:
        return "ended"
    return "active"


def describe_policy(root: Path, host: str = DSH, session: str = "") -> dict[str, Any]:
    mode, source, revision = "off", "none", 0
    state: dict[str, Any] = {}
    relation = "unknown"
    store = StateStore(root)
    try:
        mode, source, revision = _configuration(
            _object(root / ".fundev/install-manifest.json"), host
        )
        state = _object(store.workflow_path)
        life = lifecycle(root, state, enrolled=mode != "off")
        if life == "none" and store.latest_path.exists():
            last = _object(store.latest_path)
            if mode != "off" or (valid_owner(last) and last.get("status") not in TERMINAL):
                life = "recovery"
    except (ValueError, OSError, RuntimeError, TypeError):
        life = "recovery"
    if life == "recovery":
        decision, reason = "block", "recovery"
    elif life == "active":
        if session and host == DSH and valid_owner(state):
            relation = "owner" if state["dsh_binding"]["session_id"] == session else "other"
        decision = "bound" if relation == "owner" else "block"
        reason = "active"
    elif mode == "strict":
        decision, reason = "block", "strict_idle"
    else:
        decision, reason = "host", "idle" if mode == "on_demand" else "off"
    return dict(
        mode=mode,
        source=source,
        policy_revision=revision,
        lifecycle=life,
        item=state["work_item_id"] if valid_owner(state) else "",
        relation=relation,
        decision=decision,
        reason=reason,
        task_revision=state.get("revision", 0) if type(state.get("revision")) is int else 0,
    )


def change_mode(root: Path, host: str, mode: str) -> dict[str, Any]:
    from .integrations.install_manifest import save_install_manifest

    if mode not in MODES:
        raise ValueError("未知管理模式")
    file = root / ".fundev/install-manifest.json"
    ensure_plain_path(file)
    if not file.is_file():
        raise ValueError("当前项目未接入此宿主，请先在目标项目安装接入。")
    store = StateStore(root)
    ensure_plain_path(store.lock_path)
    with store.exclusive_commit():
        receipt = _object(file)
        old, source, revision = _configuration(receipt, host)
        if source == "none":
            raise ValueError("当前项目未接入此宿主，请先安装项目接入。")
        if old != mode or source == "legacy_project":
            if describe_policy(root, host)["lifecycle"] in ("active", "recovery"):
                raise ValueError("项目仍有活动任务或待恢复记录，不能改变管理模式。")
            receipt["targets"][host]["enforcement"] = {"mode": mode, "revision": revision + 1}
            save_install_manifest(root, receipt)
        return {**describe_policy(root, host), "previous_mode": old}


def policy_text(policy: dict[str, Any]) -> str:
    labels = {"off": "未接入或已停用", "strict": "强制管理", "on_demand": "按需管理"}
    reasons = {
        "strict_idle": "修改前须启动工作项",
        "off": "普通操作由宿主处理",
        "idle": "无活动任务，日常操作交给宿主",
        "active": "活动任务受保护，请核对会话归属",
        "recovery": "项目记录需恢复，暂不能核验写入权限",
    }
    text = f"管理模式 {labels[policy['mode']]}。{reasons[policy['reason']]}。"
    if policy.get("item"):
        text += f" 工作项 {policy['item']}，修订 {policy['task_revision']}。"
    if policy["source"] == "legacy_project" and policy["mode"] == "strict":
        text += "沿用旧项目设置。空闲时可运行 fundev enforce mode on-demand --host dsh。"
    return text


def main() -> int:
    if not sys.flags.isolated or not sys.dont_write_bytecode or len(sys.argv) != 3:
        return 2
    root = Path(sys.argv[1])
    if not root.is_absolute() or root.parent == root or not root.is_dir():
        return 2
    ensure_plain_path(root)
    result = describe_policy(root, session=sys.argv[2])
    print(json.dumps({"protocol": "project-policy-v1", **result}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
