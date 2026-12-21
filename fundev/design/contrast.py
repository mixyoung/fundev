"""Conservative sRGB checks for explicit foreground/background pairs, not page conformance."""

from __future__ import annotations

import re

RGBA = tuple[float, float, float, float]


def _parse(value: str) -> RGBA | None:
    value = value.strip().lower()
    if re.fullmatch(r"#(?:[a-f0-9]{3,4}|[a-f0-9]{6}|[a-f0-9]{8})", value):
        digits = value[1:]
        if len(digits) <= 4:
            digits = "".join(c * 2 for c in digits)
        r, g, b, a = bytes.fromhex(digits.ljust(8, "f"))
        return r, g, b, a / 255
    match = re.fullmatch(
        r"rgba?\(\s*(\d+)\s*,\s*(\d+)\s*,\s*(\d+)(?:\s*,\s*(\d*\.?\d+))?\s*\)",
        value,
    )
    if not match:
        return None
    r, g, b = (int(c) for c in match.groups()[:3])
    alpha = float(match.group(4) or 1)
    if max(r, g, b) > 255 or alpha > 1:
        return None
    return r, g, b, alpha


def _linear(channel: float) -> float:
    x = channel / 255
    return x / 12.92 if x <= 0.04045 else float(((x + 0.055) / 1.055) ** 2.4)


def _luminance(rgb: tuple[float, ...]) -> float:
    return sum(w * _linear(c) for w, c in zip((0.2126, 0.7152, 0.0722), rgb))


def contrast_ratio(foreground: str, background: str) -> float | None:
    fg, bg = _parse(foreground), _parse(background)
    if fg is None or bg is None or bg[3] != 1:
        return None
    alpha = fg[3]
    visible = tuple(fg[i] * alpha + bg[i] * (1 - alpha) for i in range(3))
    dark, light = sorted((_luminance(visible), _luminance(bg)))
    return (light + 0.05) / (dark + 0.05)


def on_color(background: str) -> str:
    """Pick readable ink for opaque catalog colors, never claim runtime conformance."""
    white = contrast_ratio("#fff", background)
    if white is None:
        raise ValueError(f"Expected opaque sRGB catalog color, got {background!r}")
    return "#FFFFFF" if white >= 4.5 else "#000000"
