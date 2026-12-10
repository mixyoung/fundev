"""Normalize only the intentional JAM rename for frozen-renderer comparisons."""

from __future__ import annotations

import sys
from types import ModuleType

from tests.fixtures.frozen_skill_template import INITIAL_RENDER_COMMIT, verified_historical_blob
from tests.fixtures.historical_imports import ensure_historical_imports
from tests.fixtures.legacy_names import current_render_text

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


_MODULE_PINS = {
    "seeai_design_system": "07625e575173a2e8b59a479e273912807fb0ae0828f1d406028fe827b2dc6618",
    "seeai_smoke_scenarios": "908657320e4f630696895ae6d046399a1b7e87e5d1532941042b5142d15ba959",
}
_PRE_JAM_COMMIT = "ff896709eea96def061f0ea59a3eb41e5b33222c"
_DSH_COPY_PINS = {
    "fundev": (
        "fundev",
        "0473c8e59f513b90979fc8963b3001703fb915616b0f0ae84417e4571e33758e",
    ),
    "fundev-jam": (
        "fundev-seeai",
        "060dd521adc41312700182169d8c5fbe50c59da0188425341dc70cc43b9e707e",
    ),
}


def ensure_jam_historical_imports() -> None:
    """Load the original dependencies shared by the frozen renderers, never current JAM code."""
    ensure_historical_imports()
    for part, digest in _MODULE_PINS.items():
        name = f"super_dev.{part}"
        source = verified_historical_blob(INITIAL_RENDER_COMMIT, f"super_dev/{part}.py", digest)
        module = ModuleType(name)
        module.__package__ = "super_dev"
        sys.modules[name] = module
        exec(compile(source, name, "exec"), module.__dict__)


def dsh_skill_before_jam(current_name: str) -> str:
    """Read the tracked DSH copy immediately before the path rename."""
    directory, digest = _DSH_COPY_PINS[current_name]
    return verified_historical_blob(
        _PRE_JAM_COMMIT, f".dsh/skills/{directory}/SKILL.md", digest
    ).decode("utf-8")


def jam_comparison_text(text: str) -> str:
    """Map either historical or current output to the same intentional JAM wording."""
    normalized = current_render_text(text)
    for old, new in _REPLACEMENTS:
        normalized = normalized.replace(old, new)
    return normalized
