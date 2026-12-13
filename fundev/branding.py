"""统一终端输出格式与阶段标识。"""

from __future__ import annotations

from . import __version__
from .workflow_contract import STANDARD_PHASE_CHAIN
from .workflow_stage_truth import canonical_stage_for_engine_phase

LOGO_COMPACT = "Fundev"
VERSION = __version__

PHASE_NAMES = {stage.key: stage.title for stage in STANDARD_PHASE_CHAIN}
PHASE_NUMBERS = {key: i for i, key in enumerate(PHASE_NAMES, start=1)}
_DOCUMENT_STEPS = {"prd", "architecture", "uiux"}


def _stage_label(phase: str) -> str:
    key = "docs" if phase in _DOCUMENT_STEPS else canonical_stage_for_engine_phase(phase)
    if key not in PHASE_NAMES:
        return phase
    return f"[{PHASE_NUMBERS[key]}/{len(PHASE_NAMES)}] {PHASE_NAMES[key]}"


PHASE_EXPERTS: dict[str, str] = {
    "research": "PM + ARCHITECT",
    "prd": "PM",
    "architecture": "ARCHITECT + DBA",
    "uiux": "UI + UX",
    "spec": "PM + CODE",
    "frontend": "CODE + UI",
    "backend": "CODE + DBA",
    "quality": "QA + SECURITY",
    "delivery": "DEVOPS + QA",
}


def banner(title: str = "", phase: str = "") -> str:
    """生成品牌横幅，宿主终端和用户都能看到。"""
    lines = []
    lines.append(f"{'=' * 60}")
    if phase:
        expert = PHASE_EXPERTS.get(phase, "")
        lines.append(f"  {LOGO_COMPACT} v{VERSION} | {_stage_label(phase)}")
        if expert:
            lines.append(f"  Expert: {expert}")
    elif title:
        lines.append(f"  {LOGO_COMPACT} v{VERSION} | {title}")
    else:
        lines.append(f"  {LOGO_COMPACT} v{VERSION}")
    lines.append(f"{'=' * 60}")
    return "\n".join(lines)


def phase_start(phase: str) -> str:
    """阶段开始标识。"""
    expert = PHASE_EXPERTS.get(phase, "")
    lines = [
        "",
        f"{'─' * 50}",
        f"  {LOGO_COMPACT} | {_stage_label(phase)} 开始",
    ]
    if expert:
        lines.append(f"  主导专家: {expert}")
    lines.append(f"{'─' * 50}")
    return "\n".join(lines)


def phase_complete(phase: str, success: bool = True, score: float = 0.0) -> str:
    """阶段完成标识。"""
    # An engine operation can finish while its public stage still has pending work.
    status = "本步完成" if success else "本步失败"
    icon = "[OK]" if success else "[FAIL]"
    line = f"  {LOGO_COMPACT} | {_stage_label(phase)} {status}"
    if score > 0:
        line += f" (质量: {score:.1f}分)"
    return f"\n{icon} {line}"


def progress_bar(current: int, total: int, label: str = "") -> str:
    """简单的文本进度条。"""
    width = 30
    filled = int(width * current / max(total, 1))
    bar = "#" * filled + "-" * (width - filled)
    pct = int(100 * current / max(total, 1))
    text = f"  [{bar}] {pct}% ({current}/{total})"
    if label:
        text += f" {label}"
    return text


# 宿主应该在聊天中显示的阶段宣告模板
PHASE_ANNOUNCEMENT_TEMPLATE = """
**{logo} Pipeline | [{num}/9] {name}**
主导专家: {expert}
{description}
"""
