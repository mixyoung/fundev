"""Conservative refresh of existing generated text, never a blanket host setup."""

from __future__ import annotations

import json
import uuid
from pathlib import Path
from typing import Any

from . import __version__
from .integrations.managed_content import (
    block_span,
    digest,
    legacy_whole_block_record,
    ownership,
    plain_path,
    save_record,
    upsert_block,
    verified_block_record,
    verified_legacy_surface,
    write_owned_file,
)
from .integrations.manager import IntegrationManager
from .skills.skill_template import SkillTemplate


def _plain_path(path: Path) -> None:
    plain_path(path)


def _surfaces(
    project: Path, include_user: bool
) -> dict[str, tuple[Path, str, tuple[str, str] | None]]:
    """Use existing host declarations/renderers; no installer, cleanup or hook execution."""
    manager = IntegrationManager(project_dir=project)
    surfaces = {}
    for host in manager.TARGETS:
        paths = manager.collect_managed_surface_paths(host, include_user_surfaces=True)
        # Scope comes from the host declaration, not cwd containment. A user can
        # run update from HOME or a user configuration directory.
        user_paths = {
            path.absolute()
            for key, path in paths.items()
            if key.startswith(("skill:", "global-", "compatibility-protocol:"))
        }
        for skill in ("super-dev", "super-dev-seeai"):
            for path in manager.expected_skill_paths(host, skill, project_dir=project):
                paths[f"skill:{path}"] = path
        for key, path in paths.items():
            path = path.absolute()
            if not include_user and (path in user_paths or not path.is_relative_to(project)):
                continue
            if not path.is_file():
                continue  # update never introduces a new integration surface
            if path.suffix not in {".md", ".mdc", ".toml"}:
                continue  # JSON settings/hooks/plugin manifests need their own migration
            markers = None
            relative = (
                path.relative_to(project).as_posix() if path.is_relative_to(project) else path.name
            )
            if "global-agent:" in key:
                # Match setup_global_agent_surfaces: agent builders need the full
                # host-specific suffix, not just the shared "super-dev.md" basename.
                relative = path.as_posix()
            if path.name == "AGENTS.md" or (
                host == "deepseek-harness" and path.name == "AGENTS.local.md"
            ):
                markers = manager._managed_agents_markers(host)
            if host == "claude-code" and path.name == "CLAUDE.md":
                markers = (manager.CLAUDE_RULES_BEGIN, manager.CLAUDE_RULES_END)
            if path.name == "SKILL.md" and path.parent.name in {"super-dev", "super-dev-seeai"}:
                content = SkillTemplate.for_builtin(path.parent.name, host).render(host)
            elif "slash:" in key:
                builder = (
                    manager._build_toml_command_content
                    if path.suffix == ".toml"
                    else manager._build_slash_command_content
                )
                content = manager._append_flow_contract(content=builder(host), relative=relative)
            else:
                content = manager._append_flow_contract(
                    content=manager._build_file_content(target=host, relative=relative),
                    relative=relative,
                )
            surfaces[f"{host}|{key}"] = (path, content, markers)
    return surfaces


def _owned(text: str, markers: tuple[str, str] | None) -> tuple[str, int, int]:
    if markers is None:
        return text, 0, len(text)
    begin, end = markers
    if text.count(begin) != 1 or text.count(end) != 1:
        raise ValueError("托管区块缺失或重复，保留原文件")
    start = text.index(begin) + len(begin)
    stop = text.index(end)
    if start >= stop:
        raise ValueError("托管区块顺序无效")
    return text[start:stop], start, stop


def _normalized(text: str) -> str:
    return text.replace("\r\n", "\n").strip()


def _existing_surface_record(project: Path, key: str) -> dict[str, Any]:
    record = ownership(project).get(key, {})
    if not isinstance(record, dict):
        raise ValueError("安装内容归属记录损坏，保留现场")
    return record


def _save_surface_record(
    project: Path,
    surface: str,
    path: Path,
    content_hash: str,
    *,
    begin: str | None = None,
) -> None:
    host, surface_key = surface.split("|", 1)
    key = f"{path.absolute()}|{begin}" if begin is not None else str(path.absolute())
    previous = _existing_surface_record(project, key)
    record = {
        **previous,
        "sha256": content_hash,
        "pending_sha256": "",
        "host": host,
        "surface_key": surface_key,
        "template_version": __version__,
    }
    record.pop("pending_delete", None)
    if begin is not None:
        record.setdefault("prefix_hex", "")
        record.setdefault("original_exists", True)
    save_record(project, key, record)


def _whole_record(project: Path, path: Path, actual: bytes) -> dict[str, Any]:
    record = _existing_surface_record(project, str(path.absolute()))
    if record and digest(actual) not in {record.get("sha256"), record.get("pending_sha256")}:
        raise ValueError(f"保留用户修改或归属不明的文件：{path}")
    return record


def snapshot_hosts(project: Path, *, include_user: bool) -> dict[str, Any]:
    entries = []
    issues: dict[str, str] = {}
    owned_paths: set[str] = set()
    seen = set()
    for key, (path, expected, markers) in _surfaces(project, include_user).items():
        identity = (str(path), markers)
        if identity in seen:
            continue
        try:
            _plain_path(path)
            raw = path.read_bytes()
            actual = raw.decode("utf-8")
            legacy_whole = False
            verified_legacy = False
            verified_whole = False
            adopt_current_block = False
            if markers:
                span = block_span(raw, *markers)
                if span is None:
                    record = legacy_whole_block_record(project, path, markers[0], raw)
                    if record is None:
                        raise ValueError("托管块缺失，保留原文件")
                    legacy_whole = True
                    verified_legacy = True
                else:
                    current, _, _ = _owned(actual, markers)
                    record = _existing_surface_record(project, f"{path.absolute()}|{markers[0]}")
                    if record.get("pending_delete"):
                        raise ValueError("删除尚未提交，请先重跑原装卸入口")
                    if _normalized(current) == _normalized(expected) and not record:
                        # The current official block is self-verifying. Adopt it during
                        # refresh without requiring a historical receipt or touching
                        # surrounding user content. An existing but mismatched record
                        # still fails closed instead of being overwritten.
                        adopt_current_block = True
                    else:
                        record, verified_legacy = verified_block_record(
                            project, path, markers[0], raw, span
                        )
                if record.get("pending_delete"):
                    raise ValueError("删除尚未提交，请先重跑原装卸入口")
            elif key.startswith(("deepseek-harness|", "windsurf|project:")):
                record = _existing_surface_record(project, str(path.absolute()))
                if not record and key.startswith("windsurf|"):
                    record = verified_legacy_surface(
                        project, path, digest(raw), "whole", host="windsurf"
                    )
                    verified_legacy = True
                if digest(raw) not in {record.get("sha256"), record.get("pending_sha256")}:
                    raise ValueError("保留用户修改或归属不明的 DSH 内容")
                verified_whole = True
            else:
                record = _whole_record(project, path, raw)
                verified_whole = bool(record)
            old, _, _ = _owned(actual, None if legacy_whole else markers)
            # A positively identified old release need not equal today's template.
            # Ownership still requires exact path/scope/hash evidence, never a caller
            # assertion that an unknown file is safe to replace.
            if (
                _normalized(old) != _normalized(expected)
                and not verified_legacy
                and not verified_whole
            ):
                raise ValueError("内容不等于当前安装版本的模板，保留用户修改并等待手工复核")
        except (OSError, ValueError) as exc:
            issues[str(path)] = str(exc)
            continue
        seen.add(identity)
        owned_paths.add(str(path))
        entries.append(
            {
                "key": key,
                "path": str(path),
                "old": old,
                "legacy_whole": legacy_whole,
                "adopt_current_block": adopt_current_block,
            }
        )
    return {
        "entries": entries,
        "issues": [f"{p}: {v}" for p, v in issues.items() if p not in owned_paths],
    }


def refresh_hosts(project: Path, snapshot: dict[str, Any], *, include_user: bool) -> dict[str, Any]:
    surfaces = _surfaces(project, include_user)
    issues = list(snapshot.get("issues", []))
    changed: list[str] = []
    backup_dir = project / ".super-dev" / "update-backups" / uuid.uuid4().hex
    for entry in snapshot.get("entries", []):
        key = entry["key"]
        try:
            if key not in surfaces or str(surfaces[key][0]) != entry["path"]:
                raise ValueError("新版声明已变化，未自动搬移或删除原文件")
            path, content, markers = surfaces[key]
            _plain_path(path)
            original = path.read_bytes()
            text = original.decode("utf-8")
            legacy_whole = bool(entry.get("legacy_whole"))
            owned, _, _ = _owned(text, None if legacy_whole else markers)
            if owned != entry["old"]:
                raise ValueError("安装期间文件发生变化，保留现场")
            replacement = f"\n{content.rstrip()}\n" if markers else content

            span = None
            if markers:
                span = block_span(original, *markers)
                if span is None:
                    record = legacy_whole_block_record(project, path, markers[0], original)
                    if record is None or not legacy_whole:
                        raise ValueError("托管块缺失，保留原文件")
                else:
                    if legacy_whole:
                        raise ValueError("更新前托管布局已变化，保留原文件")
                    if entry.get("adopt_current_block"):
                        record = _existing_surface_record(
                            project, f"{path.absolute()}|{markers[0]}"
                        )
                        if record:
                            record, _legacy = verified_block_record(
                                project, path, markers[0], original, span
                            )
                    else:
                        record, _legacy = verified_block_record(
                            project, path, markers[0], original, span
                        )
                if record.get("pending_delete"):
                    raise ValueError("删除尚未提交，请先重跑原装卸入口")
            else:
                _whole_record(project, path, original)

            if _normalized(owned) == _normalized(replacement):
                if markers and span is not None:
                    _save_surface_record(
                        project,
                        key,
                        path,
                        digest(original[span[0] : span[1]]),
                        begin=markers[0],
                    )
                elif not markers:
                    _save_surface_record(project, key, path, digest(original))
                continue

            _plain_path(backup_dir)
            backup_dir.mkdir(parents=True, exist_ok=True)
            # Backup only the owned fragment, not surrounding private user instructions.
            (backup_dir / f"{len(changed)}.json").write_text(
                json.dumps(
                    {"path": str(path), "old": owned, "markers": markers}, ensure_ascii=False
                ),
                encoding="utf-8",
            )
            if markers:
                if entry.get("adopt_current_block") and span is not None:
                    _save_surface_record(
                        project,
                        key,
                        path,
                        digest(original[span[0] : span[1]]),
                        begin=markers[0],
                    )
                upsert_block(project, path, *markers, content, expected_current=original)
                updated = path.read_bytes()
                updated_span = block_span(updated, *markers)
                if updated_span is None:
                    raise ValueError(f"更新后托管块边界缺失：{path}")
                _save_surface_record(
                    project,
                    key,
                    path,
                    digest(updated[updated_span[0] : updated_span[1]]),
                    begin=markers[0],
                )
            else:
                if not _existing_surface_record(project, str(path.absolute())):
                    _save_surface_record(project, key, path, digest(original))
                write_owned_file(
                    project,
                    path,
                    content.encode("utf-8"),
                    legacy_host="windsurf" if key.startswith("windsurf|") else None,
                    expected_current=original,
                )
                _save_surface_record(project, key, path, digest(path.read_bytes()))
            changed.append(str(path))
        except (OSError, ValueError) as exc:
            issues.append(f"{entry['path']}: {exc}")
    return {"changed": changed, "issues": issues, "backup_dir": str(backup_dir) if changed else ""}
