"""Select bounded, advisory writing examples. Never infer workflow facts from text."""

from __future__ import annotations

import re
from functools import lru_cache
from pathlib import Path

from .workflow_stage_truth import canonical_stage_for_engine_phase

TOPICS = ("progress", "error", "confirmation", "delivery")
CASE_DIR = Path(__file__).parent / "data" / "communication"

CORE = (
    "按读者和项目已确认的术语表达。先回答眼前的问题，保留数字、范围、否定、条件、归因、"
    "时间和授权边界。改写后核对原意，清楚的原文可以保留。示例不提供项目事实、执行许可或验收结论。"
)

_SKIP = re.compile(
    r"(?:无需|不要|不必|不|禁止)(?:修改|调整|改写|变更|改|润色)(?:任何|现有)?(?:文本|文案|文字|措辞)"
    r"|(?:文字|文案|原文)(?:内容)?(?:保持)?不变|原样(?:引用|保留|输出)|逐字引用"
    r"|(?:只|仅)(?:改|修|调整|核对|实现|重构|修改)(?:代码|接口|布局|样式|弹窗宽度|后端|数据库|SQL|CSS)"
    r"|verbatim|do not (?:edit|change) (?:the )?(?:text|wording|copy)",
    re.I,
)

_PATTERNS = (
    (
        "error",
        r"错误提示|报错文案|失败提示|故障说明|错误信息|如何恢复|怎么恢复|为什么.{0,10}失败|错误原因"
        r"|解释.{0,12}(?:故障|异常|超时|错误|失败)|error (?:message|copy)|explain .{0,10}(?:error|failure)",
    ),
    (
        "confirmation",
        r"确认(?:请求|提示|文案|问题|预览|界面预览|三份文档)|(?:询问|请|提醒|等待)用户.{0,10}(?:同意|确认|授权)"
        r"|请求授权|预览确认|授权范围|approval request|confirmation (?:message|copy)",
    ),
    (
        "delivery",
        r"质量(?:报告|评分|得分|结果|摘要|检查结果)|验收结论|测试(?:摘要|结论|报告)|发布说明|更新说明|交付(?:报告|说明|结果)"
        r"|(?:多少分|[0-9.]{1,12}\s*分).{0,12}(?:项目|通过|没过)"
        r"|能否发布|release notes|quality (?:report|score)|test summary",
    ),
    (
        "progress",
        r"项目进度|进度(?:汇报|说明|报告)|汇报进度|运行历史|进度条文案|工作项恢复|做到哪|进行到哪|空状态文案|状态文案"
        r"|接着做|处理中的请求|progress (?:report|update)|run history",
    ),
)


def select_topic(phase: str, request: str = "") -> str:
    stage = canonical_stage_for_engine_phase(phase)
    if _SKIP.search(request):
        return ""
    if stage in {"docs_confirm", "preview_confirm"}:
        return "confirmation"
    for topic, pattern in _PATTERNS:
        if re.search(pattern, request, re.I):
            return topic
    if stage in {"quality", "delivery"}:
        return "delivery"
    return ""


@lru_cache(maxsize=len(TOPICS))
def builtin_case(topic: str) -> str:
    if topic not in TOPICS:
        raise ValueError("未知的沟通场景")
    return (CASE_DIR / f"{topic}.md").read_text(encoding="utf-8").strip()


def skill_guidance() -> str:
    hints = [builtin_case(key).split("\n\n", 2)[1] for key in TOPICS]
    return (
        "\n- "
        + CORE
        + "\n- "
        + "".join(hints)
        + "\n- 需要对照示例时，按当前问题选用 `fundev session reorient --topic <场景>`"
        "（进度 progress、故障 error、确认 confirmation、交付 delivery）。无需为普通代码修改加载案例。"
    )
