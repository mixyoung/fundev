"""One catalog for the Python renderer, the offline Web build and token exchange."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

START = "<!-- fundev:design:start -->"
END = "<!-- fundev:design:end -->"
RULES: dict[str, Any] = json.loads(
    (Path(__file__).resolve().parents[1] / "data/design/semantics.json").read_text(encoding="utf-8")
)
COLORS = tuple(RULES["colors"])
INTENTS = RULES["intents"]
DENSITY = RULES["density"]
DENSITY_BY_ROW = {value["row"]: key for key, value in DENSITY.items()}
if len(DENSITY_BY_ROW) != len(DENSITY):
    raise ValueError("设计行距不能映射到多个密度选项")


def palette_values(
    palette: dict[str, Any], style: str, overrides: dict[str, str]
) -> dict[str, str]:
    values = {key: palette[key] for key in COLORS}
    if style == RULES["darkStyle"]:
        values.update(RULES["darkOverrides"])
    values.update(overrides)
    return values
