"""Execution guidance shared by the host contract and phase-specific consumers."""

from .workflow_stage_truth import canonical_stage_for_engine_phase

PRINCIPLES = {
    "result": "以用户确认的目标和可验证的交付结果为准。",
    "facts": "先核对项目状态、现有架构、历史决定与验收标准，复用仍然有效的结论。",
    "normalization": "一个概念一个规范名称，一个事实一个规范来源，一个行为一个权威实现，副本从同一模板生成。",
    "acceptance": "重要任务写明目标、范围、验收条件、验证方法和证据位置，受阻时记录原因。",
    "reuse": "优先复用现有能力与适用的成熟组件，新增复杂度需有明确收益。",
    "loop": "在当前获准阶段先验证一条关键路径和高风险假设，再扩展依赖任务，保留完整交付范围。",
    "verify": "每阶段按风险执行必要检查，分别记录通过、失败、受阻和未验证的结果。",
    "authority": "授权内自主处理可逆问题。遇到越权、不可逆操作、重大风险或未授权费用，先取得相应确认。",
    "continuity": "上下文吃紧、中断或换人前，用 fundev session handoff 保存进度、决定及理由、失败尝试、风险和下一步。",
    "review": "交付前从审查者视角复核，按适用要求取得独立复审证据，修复后重新验证。",
    "truth": "保留可追溯的原始结果，披露失败。文档、任务勾选和自检声明不能替代实际实现与验收。",
    "cost": "在满足验收与质量要求的前提下，综合比较交付时间、模型与算力、人工等待、返工、维护和缺陷恢复成本。",
}

_IMPLEMENT = ("reuse", "loop", "authority", "verify")
_BY_STAGE = {
    "baseline": ("facts", "result"),
    "research": ("facts", "result", "authority"),
    "requirements": ("result", "acceptance"),
    "architecture": ("facts", "reuse", "cost"),
    "design": ("reuse", "loop"),
    "docs": ("result", "reuse", "cost"),
    "docs_confirm": ("authority", "continuity"),
    "spec": ("acceptance", "loop", "normalization"),
    "frontend": _IMPLEMENT,
    "backend": _IMPLEMENT,
    "build_fullstack": _IMPLEMENT,
    "preview_confirm": ("authority", "verify", "continuity"),
    "polish": ("verify", "review"),
    "quality": ("verify", "review", "truth"),
    "delivery": ("result", "review", "truth", "cost", "continuity"),
}


def stage_guidance(stage: str) -> str:
    key = canonical_stage_for_engine_phase(stage)
    names = _BY_STAGE.get(key, ())
    if not names:
        return ""
    return "## 当前执行要点\n\n" + "\n".join("- " + PRINCIPLES[name] for name in names)


def host_guidance() -> str:
    # A host Skill is loaded before the stage is known. Keep it self-contained.
    return (
        "## 执行与验收\n\n"
        + "\n".join(
            "- " + PRINCIPLES[name]
            for name in ("result", "authority", "loop", "acceptance", "continuity", "cost")
        )
        + "\n- 用 fundev session reorient 核对当前工作项。含验收条件的任务用 fundev spec verify 绑定测试报告和实现文件，未核实前不扩大依赖范围。"
    )
