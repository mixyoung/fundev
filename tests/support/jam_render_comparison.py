"""Normalize only the intentional JAM rename for frozen-renderer comparisons."""

from __future__ import annotations

import importlib
import sys
from types import ModuleType

from tests.fixtures.historical_imports import ensure_historical_imports
from tests.fixtures.legacy_names import (
    LEGACY_SEEAI_SKILL_NAME,
    current_render_text,
    historical_skill_name,
)

_REPLACEMENTS = (
    ("SEEAI", "JAM"),
    ("seeai", "jam"),
    ("SeeAI", "Jam"),
    ("赛事极速版", "冲刺模式"),
    ("比赛模式", "冲刺模式"),
    ("# Fundev JAM - 冲刺模式", "# Fundev 冲刺模式（jam）"),
    ("无 UI 与 JAM 沿用", "无 UI 与冲刺模式沿用"),
    ("该入口进入 Fundev JAM 冲刺模式", "该入口进入 Fundev 冲刺模式"),
    ("### JAM 模式行为", "### 冲刺模式行为"),
    ("Fundev JAM 是", "Fundev 冲刺模式是"),
    ("Fundev JAM 赛事模式已激活", "Fundev 冲刺模式已激活"),
    ("在 JAM 模式里", "在冲刺模式里"),
    ("JAM 首轮回复", "冲刺模式首轮回复"),
    ("## JAM ", "## 冲刺模式"),
    ("JAM 的文档", "冲刺模式的文档"),
    ("JAM 不是", "冲刺模式不是"),
    ("JAM 必须", "冲刺模式必须"),
    ("JAM 不应该", "冲刺模式不应该"),
    ("进入 JAM 后", "进入冲刺模式后"),
    ("在 JAM 模式中", "在冲刺模式中"),
)


def historical_jam_skill_name(current_name: str) -> str:
    if current_name == "fundev-jam":
        return LEGACY_SEEAI_SKILL_NAME
    return historical_skill_name(current_name)


def ensure_jam_historical_imports() -> None:
    """Expose renamed modules only inside the frozen-renderer test process."""
    ensure_historical_imports()
    for historical_name, current_name in (
        ("super_dev.seeai_design_system", "fundev.jam_design_system"),
        ("super_dev.seeai_smoke_scenarios", "fundev.jam_smoke_scenarios"),
    ):
        current = importlib.import_module(current_name)
        historical = ModuleType(historical_name)
        historical.__package__ = historical_name.rpartition(".")[0]
        for attribute in dir(current):
            renamed = attribute
            if attribute.startswith("JAM_"):
                renamed = f"SEEAI_{attribute[4:]}"
            elif attribute.startswith("Jam"):
                renamed = f"SeeAI{attribute[3:]}"
            elif attribute.startswith(("get_jam", "build_jam")):
                renamed = attribute.replace("jam", "seeai", 1)
            setattr(historical, renamed, getattr(current, attribute))
        sys.modules[historical_name] = historical


def jam_comparison_text(text: str) -> str:
    """Map either historical or current output to the same intentional JAM wording."""
    normalized = current_render_text(text)
    for old, new in _REPLACEMENTS:
        normalized = normalized.replace(old, new)
    return normalized
