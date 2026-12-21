"""Compare the generated projections of the same decision without modifying user artifacts."""

from __future__ import annotations

import json
import re
from typing import Any


def decision_conflicts(contract: dict[str, Any]) -> list[str]:
    """Legacy/host contracts need not contain Fundev's generated projections."""
    if contract.get("decision_format") != "fundev.design/v1":
        return []
    palette = contract.get("color_palette")
    typography = contract.get("typography_preset")
    tokens = contract.get("design_tokens")
    system = contract.get("generated_design_system")
    if not (
        isinstance(palette, dict)
        and isinstance(typography, dict)
        and isinstance(tokens, dict)
        and isinstance(system, dict)
    ):
        return ["设计值或生成结果缺失"]
    css = tokens.get("css_variables")
    if not isinstance(css, str):
        return ["CSS 变量缺失"]
    try:
        theme = json.loads(tokens["tailwind_theme"])["theme"]["extend"]
    except (TypeError, KeyError, ValueError):
        return ["Tailwind 主题缺失或无法解析"]
    if not isinstance(theme, dict):
        return ["Tailwind 主题不是对象"]
    failures: list[str] = []
    for prefix, values, system_key, theme_key, roles in (
        (
            "color",
            palette,
            "colors",
            "colors",
            (
                "primary",
                "secondary",
                "accent",
                "background",
                "text",
                "card",
                "border",
                "muted",
                "on-primary",
                "on-secondary",
            ),
        ),
        ("font", typography, "typography", "fontFamily", ("heading", "body")),
    ):
        generated = system.get(system_key)
        projected = theme.get(theme_key)
        if not isinstance(generated, dict) or not isinstance(projected, dict):
            failures.append(system_key)
            continue
        for role in roles:
            key = "surface" if role == "card" else role
            value = values.get(role)
            variable = f"--{prefix}-{key}"
            declarations = re.findall(rf"(?m)^\s*{variable}\s*:\s*([^;]+);", css)
            if (
                not value
                or generated.get(key) != value
                or projected.get(key) != value
                or declarations != [value]
            ):
                failures.append(variable)
    return failures
