"""Read-only projection of the built-in design library and current project."""

from __future__ import annotations

import csv
import hashlib
import json
import re
from dataclasses import asdict
from functools import lru_cache
from pathlib import Path
from typing import Any

from fastapi import HTTPException

from fundev.artifact_utils import resolve_work_item_identity, sanitize_artifact_name
from fundev.config import ConfigManager
from fundev.design.ui_intelligence import UIIntelligenceAdvisor
from fundev.user_directories import ensure_plain_path
from fundev.workflow_guard import collect_docs_artifact_binding

DATA = Path(__file__).resolve().parents[1] / "data" / "design"
LIMIT = 4 * 1024 * 1024


def read_bytes(path: Path, limit: int = LIMIT) -> bytes | None:
    try:
        ensure_plain_path(path)
        if not path.exists():
            return None
        if not path.is_file() or path.stat().st_size > limit:
            raise HTTPException(409, f"无法安全读取 {path.name}，请检查文件类型或大小。")
        return path.read_bytes()
    except (ValueError, OSError) as exc:
        raise HTTPException(409, f"无法安全读取 {path.name}，请核对文件和链接。") from exc


def digest(raw: bytes | None) -> str:
    return hashlib.sha256(raw).hexdigest() if raw is not None else "absent"


def json_object(raw: bytes | None, name: str) -> dict[str, Any]:
    if raw is None:
        return {}
    try:
        obj = json.loads(raw)
        if isinstance(obj, dict):
            return obj
    except (ValueError, RecursionError):
        pass
    raise HTTPException(409, f"{name} 格式无效，未覆盖原文件。")


@lru_cache(maxsize=1)
def library() -> dict[str, Any]:
    def rows(name: str, fields: str) -> list[dict[str, str]]:
        with (DATA / f"{name}.csv").open(encoding="utf-8-sig", newline="") as stream:
            return [{key: row[key] for key in fields.split()} for row in csv.DictReader(stream)]

    return {
        "references": [asdict(ref) for ref in UIIntelligenceAdvisor.DESIGN_REFERENCES],
        "colors": rows("colors", "name primary secondary accent background surface text border"),
        "typography": rows("typography", "name heading_font body_font accent_font best_for"),
        "layouts": rows("layouts", "name description structure responsive"),
        "components": rows("components", "name description props accessibility responsive"),
        "styles": rows("styles", "name keywords accessibility best_for"),
    }


def targets(root: Path) -> tuple[str, dict[str, Path]]:
    config = root / "fundev.yaml"
    read_bytes(config)
    for f in (root / "output", root / ".fundev", root / ".fundev/workflow-state.json"):
        try:
            ensure_plain_path(f)
        except (ValueError, OSError) as exc:
            raise HTTPException(409, "项目设计路径含链接。") from exc
    identity = resolve_work_item_identity(root)
    binding = collect_docs_artifact_binding(root)
    if not identity.valid or binding.get("ambiguous_prefixes"):
        raise HTTPException(409, "请先核对当前工作项和文档归属。")
    prefix = binding.get("artifact_prefix") or sanitize_artifact_name(
        ConfigManager(root).config.name or root.name
    )
    if not prefix or sanitize_artifact_name(prefix) != prefix:
        raise HTTPException(409, "无法确认设计文档前缀。")
    return prefix, {
        "config": config,
        "uiux": root / "output" / f"{prefix}-uiux.md",
        "contract": root / "output" / f"{prefix}-ui-contract.json",
    }


def project_stack(root: Path) -> list[dict[str, Any]]:
    """Only known manifest locations; never load executable project code."""
    files = [
        root / "package.json",
        root / "frontend/package.json",
        root / "web/package.json",
        root / "fundev/web/frontend/package.json",
    ]
    for group in ("apps", "packages"):
        parent = root / group
        if parent.is_dir() and not parent.is_symlink() and not parent.is_junction():
            files.extend(p / "package.json" for p in sorted(parent.iterdir())[:24] if p.is_dir())
    items = []
    for path in files:
        try:
            data = json_object(read_bytes(path, 512 * 1024), path.name)
        except HTTPException:
            continue
        deps = {}
        for field in ("dependencies", "devDependencies"):
            if isinstance(data.get(field), dict):
                deps.update(
                    {
                        key: val[:80]
                        for key, val in data[field].items()
                        if isinstance(val, str)
                        and re.fullmatch(r"[\d.~^<>= *xX|a-zA-Z+-]+", val)
                        and key.startswith(
                            (
                                "@astryxdesign/",
                                "@radix-ui/",
                                "@mui/",
                                "@headlessui/",
                                "@storybook/",
                                "lucide",
                                "react",
                                "vue",
                                "antd",
                                "element-plus",
                                "tailwindcss",
                                "@heroicons/",
                                "@tabler/",
                                "svelte",
                                "@angular/",
                            )
                        )
                    }
                )
        if deps:
            items.append({"path": path.relative_to(root).as_posix(), "packages": deps})
    return items


def design_context(root: Path) -> dict[str, Any]:
    prefix, paths = targets(root)
    raw = {k: read_bytes(v) for k, v in paths.items()}
    contract = json_object(raw["contract"], paths["contract"].name)
    config = ConfigManager(root).config
    try:
        uiux = (raw["uiux"] or b"").decode("utf-8-sig")
    except UnicodeError as exc:
        raise HTTPException(409, "界面设计文档需要 UTF-8 编码。") from exc
    rules = [
        line.strip()[:240]
        for line in uiux.split("<!-- fundev:design:start -->")[0].splitlines()
        if re.search(
            "组件库|图标库|图标系统|品牌色|主色|字体|设计令牌|页面骨架|色板|禁止更换", line
        )
    ][:12]
    stack = project_stack(root)
    fingerprint = digest(
        json.dumps(
            [
                str(root),
                prefix,
                {k: digest(v) for k, v in raw.items()},
                stack,
                digest(read_bytes(root / ".fundev/workflow-state.json")),
                digest(read_bytes(root / ".fundev/review-state/document-confirmation.json")),
            ],
            sort_keys=True,
        ).encode()
    )
    return {
        "name": config.name,
        "version": config.version,
        "frontend": config.frontend,
        "platform": config.platform,
        "domain": config.domain,
        "prefix": prefix,
        "enabled": str(config.frontend or "").lower() not in {"", "none"},
        "initialized": raw["config"] is not None,
        "revision": fingerprint,
        "files": {k: v.relative_to(root).as_posix() for k, v in paths.items()},
        "reference": config.design_inspiration_slug,
        "stack": stack,
        "rules": rules,
        "current": contract.get("fundev_workspace", {}),
        "locks": {
            key: contract.get(key)
            for key in (
                "icon_system",
                "primary_library",
                "typography_preset",
                "color_palette",
                "information_density",
                "surface_intent",
                "component_stack",
            )
            if contract.get(key)
        },
        "library": library(),
    }
