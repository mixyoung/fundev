"""Conservative refresh of existing generated text, never a blanket host setup."""

from __future__ import annotations

import json
import uuid
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from . import __version__
from .integrations.managed_content import (
    atomic_write,
    block_span,
    digest,
    legacy_whole_block_record,
    matches_record,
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
from .update_templates import matches_project_template


def _plain_path(path: Path) -> None:
    plain_path(path)


@dataclass(frozen=True)
class _Surface:
    path: Path
    template: str
    markers: tuple[str, str] | None
    user: bool


def _surfaces(project: Path, include_user: bool) -> dict[str, _Surface]:
    """Use host declarations and renderers; no installer, cleanup or hook execution."""
    manager = IntegrationManager(project_dir=project)
    project = manager.project_dir
    declared: list[tuple[str, str, Path]] = []
    user_paths: set[Path] = set()
    for host in manager.TARGETS:
        paths = manager.collect_managed_surface_paths(host, include_user_surfaces=True)
        user_paths.update(
            path.absolute()
            for key, path in paths.items()
            if key.startswith(("skill:", "global-", "compatibility-protocol:"))
        )
        for skill in ("fundev", "fundev-jam"):
            for path in manager.expected_skill_paths(host, skill, project_dir=project):
                paths[f"skill:{path}"] = path
        declared.extend((host, key, path.absolute()) for key, path in paths.items())

    surfaces = {}
    for host, key, path in declared:
        # Any declared user scope takes precedence over a coinciding project path.
        # Containment alone is insufficient when the current directory is HOME.
        in_project = path.is_relative_to(project)
        user = path in user_paths or not in_project
        if user and not include_user:
            continue
        if not path.is_file() or path.suffix not in {".md", ".mdc", ".toml"}:
            continue  # Never introduce a new surface or migrate settings/hooks/plugin manifests.
        markers = None
        relative = path.relative_to(project).as_posix() if in_project else path.name
        if key.startswith("global-agent:"):
            relative = path.as_posix()  # Agent builders need the full host-specific suffix.
        # The installer wraps only root AGENTS.md. Nested project rules such
        # as .kimi/AGENTS.md are generated and owned as entire files.
        if (path.name == "AGENTS.md" and (user or path.parent == project)) or (
            host == "deepseek-harness" and path.name == "AGENTS.local.md"
        ):
            markers = manager._managed_agents_markers(host)
        if host == "claude-code" and path.name == "CLAUDE.md":
            markers = (manager.CLAUDE_RULES_BEGIN, manager.CLAUDE_RULES_END)
        if path.name == "SKILL.md" and path.parent.name in {"fundev", "fundev-jam"}:
            content = SkillTemplate.for_builtin(path.parent.name, host).render(host)
        elif "slash:" in key:
            if path.stem == "fundev-jam":
                builder = (
                    manager._build_jam_toml_command_content
                    if path.suffix == ".toml"
                    else manager._build_jam_slash_command_content
                )
            else:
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
        surfaces[f"{host}|{key}"] = _Surface(path, content, markers, user)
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


def _lf(text: str) -> str:
    return text.replace("\r\n", "\n")


def _normalized(text: str) -> str:
    return _lf(text).strip()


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
    prefix_hex: str | None = None,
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
        if prefix_hex is not None:
            record["prefix_hex"] = prefix_hex
        record.setdefault("prefix_hex", "")
        record.setdefault("original_exists", True)
    if record != previous:
        save_record(project, key, record)


def _whole_record(project: Path, path: Path, actual: bytes, surface: str) -> dict[str, Any]:
    record = _existing_surface_record(project, str(path.absolute()))
    # Multiple hosts may declare the same physical file with different text.
    # A hash for Gemini does not authorize rewriting it as Antigravity.
    if record.get("host") and record["host"] != surface.split("|", 1)[0]:
        raise ValueError("该文件由其他宿主管理，保留原文件")
    if record.get("pending_delete"):
        raise ValueError("删除尚未提交，请先重跑原装卸入口")
    if record and not matches_record(actual, record):
        raise ValueError(f"保留用户修改或归属不明的文件：{path}")
    return record


def snapshot_hosts(project: Path, *, include_user: bool) -> dict[str, Any]:
    entries = []
    issues: dict[str, str] = {}
    owned_paths: set[str] = set()
    seen = set()
    for key, surface in _surfaces(project, include_user).items():
        path, expected, markers = surface.path, surface.template, surface.markers
        identity = (str(path), markers)
        if identity in seen:
            continue
        try:
            _plain_path(path)
            raw = path.read_bytes()
            actual = raw.decode("utf-8")
            historical_template = False
            legacy_whole = False
            verified_legacy = False
            verified_whole = False
            adopt_current_block = False
            user_template_sha256 = ""
            if surface.user:
                if markers and block_span(raw, *markers) is None:
                    raise ValueError("用户级托管块缺失，保留原文件")
            elif markers:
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
                if not matches_record(raw, record):
                    raise ValueError("保留用户修改或归属不明的 DSH 内容")
                verified_whole = True
            else:
                record = _whole_record(project, path, raw, key)
                verified_whole = bool(record)
            old, _, _ = _owned(actual, None if legacy_whole else markers)
            if surface.user:
                # Only the current installed renderer, not the project manifest,
                # can establish that this user-level fragment is safe to update.
                expected_fragment = f"\n{expected.rstrip()}\n" if markers else expected
                if _lf(old) != _lf(expected_fragment):
                    raise ValueError("用户级内容不等于当前版本的官方模板，保留原文件")
                user_template_sha256 = digest(_lf(expected_fragment).encode("utf-8"))
            elif (
                _normalized(old) != _normalized(expected)
                and not verified_legacy
                and not verified_whole
            ):
                historical_template = markers is None and matches_project_template(
                    project, key, path, actual
                )
                if not historical_template:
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
                "historical_template": historical_template,
                "adopt_current_block": adopt_current_block,
                "user_template_sha256": user_template_sha256,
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
    backup_dir = project / ".fundev" / "update-backups" / uuid.uuid4().hex
    for index, entry in enumerate(snapshot.get("entries", [])):
        key = entry["key"]
        try:
            surface = surfaces.get(key)
            if surface is None or str(surface.path) != entry["path"]:
                raise ValueError("新版声明已变化，未自动搬移或删除原文件")
            path, content, markers = surface.path, surface.template, surface.markers
            _plain_path(path)
            original = path.read_bytes()
            text = original.decode("utf-8")
            legacy_whole = bool(entry.get("legacy_whole"))
            owned, start, stop = _owned(text, None if legacy_whole else markers)
            if owned != entry["old"]:
                raise ValueError("安装期间文件发生变化，保留现场")
            replacement = f"\n{content.rstrip()}\n" if markers else content

            span = None
            prefix_hex = None
            user_binding = entry.get("user_template_sha256")
            if surface.user:
                if legacy_whole or user_binding != digest(_lf(owned).encode("utf-8")):
                    raise ValueError("缺少升级前的用户级官方模板绑定，保留原文件")
                if markers and block_span(original, *markers) is None:
                    raise ValueError("用户级托管块缺失，保留原文件")
            elif user_binding:
                raise ValueError("用户级文件的声明范围已变化，保留原文件")
            elif markers:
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
                prefix_hex = record.get("prefix_hex")
            else:
                _whole_record(project, path, original, key)
                if entry.get("historical_template") and not matches_project_template(
                    project, key, path, text
                ):
                    raise ValueError("旧版模板或项目接入记录已变化，保留原文件")

            if _normalized(owned) == _normalized(replacement):
                if surface.user:
                    continue  # Never claim user-global files in a project manifest.
                if markers and span is not None:
                    _save_surface_record(
                        project,
                        key,
                        path,
                        digest(original[span[0] : span[1]]),
                        begin=markers[0],
                        prefix_hex=prefix_hex,
                    )
                elif not markers:
                    _save_surface_record(project, key, path, digest(original))
                continue

            _plain_path(backup_dir)
            backup_dir.mkdir(parents=True, exist_ok=True)
            # Backup only the owned fragment, not surrounding private user instructions.
            (backup_dir / f"{index}.json").write_text(
                json.dumps(
                    {"path": str(path), "old": owned, "markers": markers}, ensure_ascii=False
                ),
                encoding="utf-8",
            )
            if surface.user:
                newline = "\r\n" if "\r\n" in owned else "\n"
                updated_text = text[:start] + _lf(replacement).replace("\n", newline) + text[stop:]
                atomic_write(
                    path, updated_text.encode("utf-8"), expected=original, check_current=True
                )
            elif markers:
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
                if entry.get("historical_template") and b"\r\n" in original:
                    content = _lf(content).replace("\n", "\r\n")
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
