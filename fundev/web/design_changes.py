"""Design decisions edit only the active project's files, never its approval records."""

from __future__ import annotations

import base64
import json
import re
from datetime import UTC, datetime
from pathlib import Path
from typing import Any, Literal

import yaml
from fastapi import HTTPException
from pydantic import BaseModel, ConfigDict, Field, field_validator

from fundev.atomic_io import atomic_write_bytes
from fundev.config import ConfigManager
from fundev.creators.document_generator import DocumentGenerator
from fundev.design.generator import DesignSystem
from fundev.design.ui_intelligence import UIIntelligenceAdvisor
from fundev.state_store import StateStore, StateStoreError
from fundev.user_directories import ensure_plain_path

from .design_catalog import LIMIT, design_context, digest, json_object, library, read_bytes, targets

START = "<!-- fundev:design:start -->"
END = "<!-- fundev:design:end -->"
COLORS = ("primary", "secondary", "accent", "background", "surface", "text", "border")
INTENTS = {
    "operate": "高频操作",
    "read": "阅读信息",
    "persuade": "介绍与转化",
    "experience": "探索与创作",
}


class Selection(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True, str_strip_whitespace=True)
    product: Literal["dashboard", "saas", "landing", "content", "ecommerce", "general"]
    intent: Literal["operate", "read", "persuade", "experience"]
    screen: str = Field(min_length=1, max_length=60)
    audience: str = Field(min_length=1, max_length=80)
    notes: str = Field("", max_length=300)
    reference: str
    palette: str
    font: str
    layout: str
    style: str
    density: Literal["compact", "comfortable"]
    component: str = Field("", max_length=240, pattern=r"^[\w./# -]*$")
    figma: str = Field(
        "",
        max_length=400,
        pattern=r"^(?:https://(?:www\.)?figma\.com/(?:design|file|proto)/[A-Za-z0-9%?=&._:/+#~-]+)?$",
    )
    radius: int = Field(ge=0, le=24)
    overrides: dict[str, str] = Field(default_factory=dict)

    @field_validator("screen", "audience", "notes")
    @classmethod
    def single_line(cls, value: str) -> str:
        if re.search(r"[\x00-\x1f<>]", value):
            raise ValueError("请使用单行纯文本")
        return value

    @field_validator("overrides")
    @classmethod
    def valid_colors(cls, value: dict[str, str]) -> dict[str, str]:
        if any(
            k not in COLORS or not re.fullmatch(r"#[0-9A-Fa-f]{6}", v) for k, v in value.items()
        ):
            raise ValueError("仅支持语义颜色和六位十六进制色值")
        return value


class DesignChange(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)
    revision: str = Field(pattern=r"^[0-9a-f]{64}$")
    selection: Selection
    acknowledged: bool = False
    plan_id: str = ""


class Restore(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)
    revision: str = Field(pattern=r"^[0-9a-f]{64}$")
    change_id: str = Field(pattern=r"^[0-9a-f]{64}$")


def encode(value: Any) -> bytes:
    return (json.dumps(value, ensure_ascii=False, indent=2, allow_nan=False) + "\n").encode()


def contrast(first: str, second: str) -> float:
    def lum(color: str) -> float:
        channels = [int(color[i : i + 2], 16) / 255 for i in (1, 3, 5)]
        return sum(
            weight * (v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4)
            for v, weight in zip(channels, (0.2126, 0.7152, 0.0722), strict=True)
        )

    a, b = lum(first) + 0.05, lum(second) + 0.05
    return max(a, b) / min(a, b)


def tokens(s: Selection) -> dict[str, Any]:
    def find(key: str, name: str, field: str = "name") -> dict[str, Any]:
        for item in library()[key]:
            if item[field] == name:
                return dict(item)
        raise HTTPException(422, f"未识别的设计选项：{name[:60]}")

    palette = find("colors", s.palette)
    colors = {key: palette[key] for key in COLORS}
    if s.style == "Dark Mode":
        colors.update(background="#101820", surface="#1B2836", text="#F4F7FB", border="#435469")
    colors.update(s.overrides)
    font = find("typography", s.font)
    find("styles", s.style)
    return {
        "colors": colors,
        "font": {
            "heading": font["heading_font"],
            "body": font["body_font"],
            "accent": font["accent_font"],
        },
        "radius": s.radius,
        "row": 8 if s.density == "compact" else 16,
        "layout": find("layouts", s.layout),
        "reference": find("references", s.reference, "slug"),
    }


def brief(s: Selection, t: dict[str, Any]) -> str:
    signals = "、".join(t["reference"]["signals"])
    colors = t["colors"]
    return "\n".join(
        [
            "## 设计系统 · " + s.screen,
            f"- 场景　{INTENTS[s.intent]}，面向{s.audience}。{s.notes}",
            f"- 项目组件　{s.component or '按原项目核对'}。设计来源　{s.figma or '未关联外部文件'}。",
            f"- 设计方向　{s.style}，参考 {t['reference']['name']} 的{signals}。",
            f"- 色彩　主操作 {colors['primary']}，背景 {colors['background']}，表面 {colors['surface']}，正文 {colors['text']}。",
            f"- 字体　标题 {t['font']['heading']}，正文 {t['font']['body']}，缺失时沿用项目回退字体。",
            f"- 布局　{t['layout']['structure']}。{t['layout']['responsive']}。行内边距 {t['row']}px，圆角 {s.radius}px。",
            "- 验证　沿用项目组件和图标。核对正常、加载、空数据、失败、冲突、长文本、禁用及键盘操作。",
            "- 变更边界　这是待审阅的设计修订。若与既有要求冲突，需先核对差异并重新确认，再实施。",
        ]
    )


def prepare(root: Path, req: DesignChange) -> dict[str, Any]:
    ctx = design_context(root)
    if ctx["revision"] != req.revision:
        raise HTTPException(409, "项目或确认记录已变化，请重新读取并比较。")
    if not ctx["initialized"] or not ctx["enabled"]:
        raise HTTPException(409, "当前项目未初始化或没有界面。")
    s = req.selection
    t = tokens(s)
    colors = t["colors"]
    if min(contrast(colors["text"], colors[k]) for k in ("surface", "background")) < 4.5:
        raise HTTPException(422, "正文与背景或表面对比度低于 4.5，请先调整。")
    if s.component:
        part = next((item for item in ctx["parts"] if item["key"] == s.component), None)
        if not part:
            raise HTTPException(409, "原组件已移动或不可用，需重新映射。")
        t["component"] = part
    conflicts = []
    if ctx["rules"]:
        conflicts.append("原界面文档有明确要求，请逐条核对下列内容。")
    if ctx["reference"] and ctx["reference"] != s.reference:
        conflicts.append("将修改已选的参考方向。")
    if ctx["locks"]:
        conflicts.append(
            "保留组件库、图标库和原技术栈。核对新配色、字体、密度和布局是否与原有设计一致。"
        )
    if (root / ".fundev/review-state/document-confirmation.json").is_file():
        conflicts.append("已有文档审阅记录。材料变更后需要重新核对，不会替你确认。")
    plan_id = digest(encode([req.revision, s.model_dump(), t]))
    return {
        "id": plan_id,
        "files": ctx["files"],
        "brief": brief(s, t),
        "conflicts": conflicts,
        "rules": ctx["rules"],
        "locks": ctx["locks"],
        "tokens": t,
        "previous": ctx["current"].get("selection", {}) if isinstance(ctx["current"], dict) else {},
        "reference": ctx["reference"],
    }


def update_slug(raw: bytes, slug: str) -> bytes:
    text = raw.decode("utf-8")
    tree = yaml.compose(text, Loader=yaml.SafeLoader)
    if not isinstance(tree, yaml.MappingNode) or tree.flow_style:
        raise HTTPException(409, "配置不是常规 YAML 映射，已保留原文件。")
    nodes = [v for k, v in tree.value if k.value == "design_inspiration_slug"]
    if len(nodes) > 1 or (nodes and not isinstance(nodes[0], yaml.ScalarNode)):
        raise HTTPException(409, "设计参考配置不唯一或含复杂表达式。")
    if nodes:
        node = nodes[0]
        new = text[: node.start_mark.index] + json.dumps(slug) + text[node.end_mark.index :]
    else:
        nl = "\r\n" if "\r\n" in text else "\n"
        new = (
            text
            + ("" if text.endswith("\n") else nl)
            + "design_inspiration_slug: "
            + json.dumps(slug)
            + nl
        )
    if yaml.safe_load(new) != {**yaml.safe_load(text), "design_inspiration_slug": slug}:
        raise HTTPException(409, "无法只更新设计参考字段。")
    return new.encode()


def render(
    root: Path, prefix: str, old: dict[str, bytes | None], s: Selection, plan: dict[str, Any]
) -> dict[str, bytes]:
    cfg = ConfigManager(root).config
    generator = DocumentGenerator(
        name=prefix,
        description=cfg.description,
        frontend=cfg.frontend,
        platform=cfg.platform,
        backend=cfg.backend,
        domain=cfg.domain,
        ui_library=cfg.ui_library or "沿用项目现有组件",
        design_inspiration_slug=s.reference,
        language_preferences=cfg.language_preferences,
    )
    doc = old["uiux"].decode("utf8") if old["uiux"] is not None else generator.generate_uiux()
    section = f"{START}\n{plan['brief']}\n{END}"
    if START in doc or END in doc:
        if doc.count(START) != 1 or doc.count(END) != 1 or doc.index(START) >= doc.index(END):
            raise HTTPException(409, "设计区段被手动修改，请核对标记。")
        doc = doc[: doc.index(START)] + section + doc[doc.index(END) + len(END) :]
    else:
        doc += "\n\n" + section + "\n"
    contract = (
        json_object(old["contract"], "界面约束")
        if old["contract"] is not None
        else generator.generate_ui_contract()
    )
    t = plan["tokens"]
    colors = dict(t["colors"])
    for key in ("primary", "secondary"):
        colors["on-" + key] = max(("#000000", "#ffffff"), key=lambda fg: contrast(fg, colors[key]))
    for key in (
        "analysis",
        "generated_design_system",
        "typography_preset",
        "color_palette",
        "design_tokens",
    ):
        if not isinstance(contract.setdefault(key, {}), dict):
            raise HTTPException(409, "原界面约束格式不兼容，未写入。")
    contract["analysis"].update(
        product_type=s.product, style=s.style, design_inspiration_slug=s.reference
    )
    contract["color_palette"].update({**colors, "card": colors["surface"], "name": s.palette})
    contract["color_palette_dark"] = UIIntelligenceAdvisor.generate_dark_variant(
        contract["color_palette"]
    )
    contract["typography_preset"].update(**t["font"], css_import="")
    contract.update(
        surface_intent=s.intent,
        information_density="high" if s.density == "compact" else "medium",
        selected_design_reference=t["reference"],
        fundev_workspace={"id": plan["id"], "selection": s.model_dump(), "tokens": t},
    )
    system = contract["generated_design_system"]
    for key, values in {
        "colors": colors,
        "typography": t["font"],
        "spacing": {"row": f"{t['row']}px"},
        "radius": {"element": f"{s.radius}px", "lg": f"{s.radius}px"},
    }.items():
        if not isinstance(system.setdefault(key, {}), dict):
            raise HTTPException(409, "原设计令牌格式不兼容，未写入。")
        system[key].update(values)
    ds = DesignSystem(
        name=prefix,
        description=cfg.description,
        **{
            k: system.get(k, {})
            for k in ("colors", "typography", "spacing", "radius", "shadows", "animations")
        },
    )
    contract["design_tokens"].update(
        css_variables=ds.to_css_variables(),
        tailwind_theme=json.dumps(ds.to_tailwind_config(), ensure_ascii=False, indent=2),
    )
    return {
        "config": update_slug(old["config"] or b"", s.reference),
        "uiux": doc.encode(),
        "contract": encode(contract),
    }


def history_dir(root: Path, prefix: str) -> Path:
    folder = root / ".fundev" / "design-history" / prefix
    ensure_plain_path(folder)
    return folder


def history(root: Path, prefix: str) -> list[dict[str, Any]]:
    folder = history_dir(root, prefix)
    files = sorted(folder.glob("*.json"), key=lambda p: p.stat().st_mtime_ns, reverse=True)[:20]
    result = []
    for path in files:
        if not re.fullmatch(r"[0-9a-f]{64}", path.stem):
            continue
        item = json_object(read_bytes(path, 16 * 1024 * 1024), path.name)
        if item.get("prefix") != prefix or item.get("id") != path.stem:
            continue
        result.append({k: item.get(k) for k in ("id", "created", "screen", "reference", "status")})
    return result


def _backup_config(before: bytes, after: bytes) -> dict[str, Any]:
    # Keep only the replaced scalar (or the insertion range), never the rest of the YAML.
    start = 0
    while start < min(len(before), len(after)) and before[start] == after[start]:
        start += 1
    common = 0
    while (
        common < min(len(before), len(after)) - start and before[-1 - common] == after[-1 - common]
    ):
        common += 1
    return {
        "start": start,
        "end": len(after) - common,
        "scalar": base64.b64encode(before[start : len(before) - common]).decode("ascii"),
    }


def _restore_config(item: dict[str, Any], current: bytes | None) -> bytes:
    if not current:
        raise HTTPException(409, "未找到配置文件。")
    if digest(current) == item["old"]:
        return current
    patch = item["data"]
    data = base64.b64decode(patch["scalar"], validate=True)
    restored = current[: patch["start"]] + data + current[patch["end"] :]
    a, b = yaml.safe_load(current), yaml.safe_load(restored)
    if not isinstance(a, dict) or not isinstance(b, dict):
        raise HTTPException(409, "配置格式有误。")
    for config in (a, b):
        config.pop("design_inspiration_slug", None)
    if a != b:
        raise HTTPException(409, "回退范围超出设计字段。")
    return restored


def snapshot(
    prefix: str, change_id: str, s: Selection, old: dict[str, bytes | None], new: dict[str, bytes]
) -> dict[str, Any]:
    return {
        "id": change_id,
        "prefix": prefix,
        "screen": s.screen,
        "reference": s.reference,
        "created": datetime.now(UTC).isoformat(),
        "status": "pending",
        "files": {
            key: {
                "old": digest(raw),
                "new": digest(new[key]),
                "data": (
                    _backup_config(raw or b"", new[key])
                    if key == "config"
                    else base64.b64encode(raw).decode("ascii") if raw is not None else None
                ),
            }
            for key, raw in old.items()
        },
    }


def replace_file(path: Path, expected: bytes | None, value: bytes | None) -> None:
    if read_bytes(path) != expected:
        raise HTTPException(409, f"{path.name} 在核对后已改变，拒绝覆盖。")
    if value != expected:
        if value is None:
            path.unlink()
        else:
            atomic_write_bytes(path, value)


def transact(root: Path, req: DesignChange | Restore) -> dict[str, Any]:
    store = StateStore(root)
    try:
        ensure_plain_path(store.lock_path)
        with store.execution_lock(), store.exclusive_commit():
            prefix, paths = targets(root)
            folder = history_dir(root, prefix)
            old = {k: read_bytes(v) for k, v in paths.items()}
            ctx = design_context(root)
            if ctx["revision"] != req.revision or old != {
                k: read_bytes(v) for k, v in paths.items()
            }:
                raise HTTPException(409, "项目已经变化，请重新核对。")
            if read_bytes(root / ".fundev/checkpoints/pending-publication.json") is not None:
                raise HTTPException(409, "存在未完成的工作流写入，请先恢复。")
            previous = history(root, prefix)
            new: dict[str, bytes | None] = {}
            if isinstance(req, DesignChange):
                if any(row["status"] == "pending" for row in previous):
                    raise HTTPException(409, "存在未完成的设计应用，请先恢复。")
                plan = prepare(root, req)
                if plan["id"] != req.plan_id or not req.acknowledged:
                    raise HTTPException(409, "请核对差异和原设计约束，再明确确认应用。")
                generated = render(root, prefix, old, req.selection, plan)
                if any(len(v) > LIMIT for v in generated.values()):
                    raise HTTPException(413, "生成的文件超出安全读写范围。")
                new.update(generated)
                receipt = snapshot(prefix, plan["id"], req.selection, old, generated)
                record = folder / (req.plan_id + ".json")
                ensure_plain_path(record)
                if record.exists():
                    existing = json_object(read_bytes(record, 16 * 1024 * 1024), record.name)
                    if existing.get("status") != "restored":
                        raise HTTPException(409, "该变更已有记录，请刷新。")
                ignore = folder.parent / ".gitignore"
                ensure_plain_path(ignore)
                if not ignore.exists():
                    atomic_write_bytes(ignore, b"*\n")
                atomic_write_bytes(record, encode(receipt))
                final = "applied"
            else:
                record = folder / (req.change_id + ".json")
                receipt = json_object(read_bytes(record, 16 * 1024 * 1024), record.name)
                if (
                    receipt.get("id") != req.change_id
                    or receipt.get("prefix") != prefix
                    or receipt.get("status") not in ("pending", "applied")
                ):
                    raise HTTPException(409, "没有对应的可回退记录。")
                for key, raw in old.items():
                    item = receipt["files"][key]
                    if digest(raw) != item["new"] and not (
                        receipt["status"] == "pending" and digest(raw) == item["old"]
                    ):
                        raise HTTPException(409, f"{paths[key].name} 有后续改动，不能覆盖。")
                    value = (
                        _restore_config(item, raw)
                        if key == "config"
                        else (
                            base64.b64decode(item["data"], validate=True)
                            if item["data"] is not None
                            else None
                        )
                    )
                    if digest(value) != item["old"] or (value and len(value) > LIMIT):
                        raise HTTPException(409, "备份内容不完整。")
                    new[key] = value
                final = "restored"
            written = []
            try:
                for key, path in paths.items():
                    replace_file(path, old[key], new[key])
                    written.append(key)
                atomic_write_bytes(record, encode({**receipt, "status": final}))
            except Exception:
                for key in reversed(written):
                    replace_file(paths[key], new[key], old[key])
                if isinstance(req, DesignChange):
                    atomic_write_bytes(record, encode({**receipt, "status": "restored"}))
                raise
            return {"status": final, "id": receipt["id"], "files": ctx["files"]}
    except (OSError, StateStoreError, ValueError, KeyError, TypeError, yaml.YAMLError) as exc:
        raise HTTPException(
            409, "项目被占用，或设计文件、路径、备份格式无效，请重新核对。"
        ) from exc
