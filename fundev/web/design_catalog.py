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
from fundev.design.semantics import START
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
        for line in uiux.split(START)[0].splitlines()
        if re.search(
            "组件库|图标库|图标系统|品牌色|主色|字体|设计令牌|页面骨架|色板|禁止更换", line
        )
    ][:12]
    stack = project_stack(root)
    parts = inventory(root, stack)
    fingerprint = digest(
        json.dumps(
            [
                str(root),
                prefix,
                {k: digest(v) for k, v in raw.items()},
                stack,
                parts,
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
        "parts": parts,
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


def inventory(root: Path, stack: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Index bounded local declarations, without executing package or Storybook code."""
    result = []
    bases = {root, *[(root / m["path"]).parent for m in stack]}
    budget = 200
    for base in sorted(bases):
        stories: dict[str, list[str]] = {}
        links: dict[str, dict[str, str]] = {}
        docs: dict[str, list[str]] = {}
        for name in (
            "storybook-static/index.json",
            "storybook-static/manifests/components.json",
            "manifests/components.json",
        ):
            try:
                data = json_object(read_bytes(base / name), name)
            except HTTPException:
                continue
            entries = data.get("entries", {})
            for entry_id, story in list(entries.items())[:800] if isinstance(entries, dict) else []:
                if isinstance(story, dict) and story.get("type") == "story":
                    key = str(story.get("title", "")).split("/")[-1]
                    label = str(story.get("name", ""))[:100]
                    stories.setdefault(key, []).append(label)
                    if (
                        re.fullmatch(r"[A-Za-z0-9_-]{1,180}", entry_id)
                        and len(links.get(key, {})) < 20
                    ):
                        links.setdefault(key, {})[label] = entry_id
            entries = data.get("components", {})
            nodes = list(entries.values()) if isinstance(entries, dict) else entries
            for node in nodes[:400] if isinstance(nodes, list) else []:
                if not isinstance(node, dict):
                    continue
                props = (
                    node.get("props") or node.get("reactComponentMeta", {}).get("props", {})
                    if isinstance(node.get("reactComponentMeta", {}), dict)
                    else {}
                )
                key = str(
                    node.get("name") or node.get("displayName") or node.get("title", "")
                ).split("/")[-1]
                if isinstance(props, dict):
                    docs[key] = list(props)[:25]
        package = next((m for m in stack if root / m["path"] == base / "package.json"), {})
        visited: set[str] = set()
        for sub in ("src/components", "components", "src", "src/pages", "src/ui"):
            folder = base / sub
            try:
                ensure_plain_path(folder)
                if not folder.is_dir():
                    continue
                files = sorted(folder.iterdir())[:180]
            except (ValueError, OSError):
                continue
            for path in files:
                if budget <= 0:
                    break
                if path.suffix not in (".tsx", ".vue", ".jsx", ".svelte") or "." in path.stem:
                    continue
                budget -= 1
                try:
                    raw = read_bytes(path, 256 * 1024)
                except HTTPException:
                    continue
                if raw is None:
                    continue
                source = raw.decode("utf8", errors="replace")
                names = re.findall(
                    r"(?m)^export\s+(?:default\s+)?(?:function|class|const)\s+([A-Z]\w*)", source
                )
                if not names and (
                    path.suffix in (".vue", ".svelte") or "export default " in source
                ):
                    names = [path.stem]
                for symbol in names[:16]:
                    relative = path.relative_to(root).as_posix()
                    key = f"{relative}#{symbol}"
                    if len(key) > 240 or not re.fullmatch(r"[\w./# -]+", key):
                        continue
                    imports = sorted(set(re.findall(r"""from\s+['"]([^'"]+)['"]""", source)))
                    versions = {
                        k: v
                        for k, v in package.get("packages", {}).items()
                        if any(dep == k or dep.startswith(k + "/") for dep in imports)
                    }
                    result.append(
                        {
                            "key": key,
                            "name": symbol,
                            "file": relative,
                            "digest": digest(raw),
                            "package": package.get("path", ""),
                            "dependencies": versions,
                            "states": stories.get(symbol, [])[:20],
                            "stories": links.get(symbol, {}),
                            "props": docs.get(symbol, []),
                        }
                    )
                    visited.add(symbol)
        for symbol in sorted((stories.keys() | docs.keys()) - visited)[:80]:
            if not symbol:
                continue
            result.append(
                {
                    "key": "",
                    "name": symbol[:100],
                    "file": "",
                    "package": package.get("path", ""),
                    "states": stories.get(symbol, [])[:20],
                    "stories": links.get(symbol, {}),
                    "props": docs.get(symbol, []),
                    "dependencies": {},
                }
            )
    return result
