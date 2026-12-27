"""Bounded data-only import for DESIGN.md, semantic CSS and DTCG tokens."""

from __future__ import annotations

import json
import math
import re
from typing import Any

import yaml
from fastapi import HTTPException
from pydantic import BaseModel, ConfigDict, Field

from fundev.design.semantics import COLORS, DENSITY_BY_ROW

from .design_changes import Selection, tokens


class ImportRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")
    text: str = Field(min_length=1, max_length=131072)
    base: Selection


def _hex(value: Any) -> str:
    if isinstance(value, str) and re.fullmatch(r"#[\da-fA-F]{6}", value):
        return value
    if isinstance(value, dict) and value.get("colorSpace") == "srgb" and value.get("alpha", 1) == 1:
        parts = value.get("components")
        if (
            isinstance(parts, list)
            and len(parts) == 3
            and all(type(x) in (float, int) and math.isfinite(x) and 0 <= x <= 1 for x in parts)
        ):
            return "#" + "".join(f"{round(x*255):02X}" for x in parts)
    raise ValueError("需要六位颜色或不透明 sRGB")


def _source(text: str) -> tuple[dict[str, Any], str, list[str]]:
    text = text.strip().lstrip("\ufeff").replace("\r\n", "\n")
    warnings = []
    if text.startswith("---\n"):
        _, raw, body = text.split("---", 2)
        # Avoid expanding aliases, merging YAML objects or evaluating tags.
        if any(
            isinstance(t, (yaml.tokens.AliasToken, yaml.tokens.AnchorToken, yaml.tokens.TagToken))
            for t in yaml.scan(raw)
        ):
            raise ValueError("不支持 YAML 引用")
        data = yaml.safe_load(raw)
        if body.strip():
            warnings.append("正文仅供阅读，未作为执行指令导入。")
        kind = "DESIGN.md"
    elif text.startswith("{"):
        data = json.loads(text)
        kind = "设计令牌 JSON"
    else:
        values = dict(re.findall(r"--color-([\w-]+)\s*:\s*(#[\da-fA-F]{6})\s*;", text))
        if not values:
            raise ValueError("未发现可用的颜色")
        data = {"colors": values}
        kind = "CSS 变量"
        warnings.append("只读取 --color-* 六位颜色。样式、外部链接及其他声明均未执行。")
    if not isinstance(data, dict):
        raise ValueError("需要对象")
    return data, kind, warnings


def import_draft(req: ImportRequest) -> dict[str, Any]:
    try:
        source, kind, warnings = _source(req.text)
        ext = source.get("$extensions", {})
        saved = ext.get("fundev.design") if isinstance(ext, dict) else None
        selection = Selection.model_validate(saved) if saved else req.base
        tokens(selection)
        data = selection.model_dump()
        nodes: dict[str, Any] = {}

        def visit(node: Any, key: str, depth: int) -> None:
            if depth > 12 or len(nodes) > 500:
                raise ValueError("嵌套过深或数目超限")
            if isinstance(node, dict) and "$value" not in node and "colorSpace" not in node:
                for child, value in node.items():
                    if not isinstance(child, str):
                        raise ValueError("需要名称")
                    if child.startswith("$"):
                        if child not in ("$description", "$type", "$extensions"):
                            warnings.append((key + "." + child)[:100])
                        continue
                    visit(value, (key + "." + child).strip("."), depth + 1)
            elif key:
                nodes[key] = node.get("$value", node) if isinstance(node, dict) else node

        visit(source, "", 0)

        def resolve(key: str, seen: set[str]) -> Any:
            if key in seen or len(seen) > 32 or key not in nodes:
                raise ValueError("引用无效或循环")
            value = nodes[key]
            if isinstance(value, str) and value.startswith("{") and value.endswith("}"):
                return resolve(value[1:-1], seen | {key})
            if isinstance(value, dict) and "$ref" in value:
                raise ValueError("不支持的引用")
            return value

        overrides = dict(selection.overrides)
        mapped = []
        for key in nodes:
            value = resolve(key, set())
            name = key.split(".")[-1]
            if name in COLORS and key in (name, "color." + name, "colors." + name):
                overrides[name] = _hex(value)
            elif (
                key in ("radius.element", "spacing.row")
                and isinstance(value, dict)
                and value.get("unit") == "px"
            ):
                n = value["value"]
                if type(n) is not int:
                    raise ValueError("无效尺寸")
                if key == "radius.element":
                    data["radius"] = n
                elif n in DENSITY_BY_ROW:
                    data["density"] = DENSITY_BY_ROW[n]
                else:
                    warnings.append(key)
                    continue
            elif (
                key in ("type.body", "type.heading")
                and saved
                and value == tokens(selection)["font"][name]
            ):
                pass
            else:
                warnings.append(key[:100])
                continue
            mapped.append(key)
        if not mapped and not saved:
            raise HTTPException(422, "没有可映射的语义令牌。保留原文件，先核对颜色或尺寸字段。")
        data["overrides"] = overrides
        result = Selection.model_validate(data)
        return {
            "format": kind,
            "selection": result.model_dump(),
            "mapped": mapped,
            "warnings": warnings,
        }
    except (ValueError, TypeError, KeyError, OverflowError, RecursionError, yaml.YAMLError) as exc:
        raise HTTPException(
            422, "文件格式、值或引用无效。请检查颜色、单位、循环或缺失引用。"
        ) from exc
