"""Resolve the scope of a host check independently of machine discovery."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from .catalogs import HOST_TOOL_IDS, normalize_host_tool_id
from .config import ConfigManager
from .integrations.install_manifest import load_install_manifest


def _known_hosts(names: list[str]) -> list[str]:
    normalized = (normalize_host_tool_id(name) for name in names if isinstance(name, str))
    return list(dict.fromkeys(name for name in normalized if name in HOST_TOOL_IDS))


def resolve_doctor_targets(
    project: Path,
    *,
    host: str | None,
    auto: bool,
    all_hosts: bool,
    available: list[str],
    detected: list[str],
) -> tuple[list[str], str]:
    """An explicit request takes precedence. Never broaden an empty selection."""
    if host:
        return [host], "host"
    if auto:
        return list(detected), "auto"
    if all_hosts:
        return list(available), "all"

    config = ConfigManager(project).load()
    profile = config.host_profile_targets
    if config.host_profile_enforce_selected and profile:
        selected = _known_hosts(profile) if isinstance(profile, list) else []
        return selected, "profile"

    # A missing Skill must still be diagnosed. A shared AGENTS.md or a program
    # on PATH does not prove that this project selected that host.
    entries = load_install_manifest(project)["targets"]
    if entries:
        names = [
            entry.get("host") or name for name, entry in entries.items() if isinstance(entry, dict)
        ]
        return _known_hosts(names), "manifest"
    if isinstance(profile, list) and profile:
        return _known_hosts(profile), "profile"
    return [], "unconfigured"


def doctor_candidates(
    targets: list[str],
    detected: list[str],
    hosts: dict[str, Any],
    preferred: str,
) -> tuple[list[str], list[str]]:
    """Keep guidance within the check and prefer a ready host for the current task."""
    candidates = [t for t in targets if hosts[t].get("ready")] or targets
    visible = [t for t in detected if t in candidates]
    if preferred in candidates:
        return visible, [preferred]
    return visible, visible or candidates


def empty_project_card() -> dict[str, Any]:
    """No project selection is distinct from a machine without installed tools."""
    return {
        "scenario": "no-project-host",
        "title": "当前项目尚未选择宿主",
        "summary": "没有可检查的项目宿主，未执行诊断或修复。",
        "first_action": "fundev",
        "next_actions": ["fundev"],
        "secondary_actions": [],
        "lines": [],
        "workflow_context": {},
    }
