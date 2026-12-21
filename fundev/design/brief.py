"""Shared, advisory product signals. Existing design decisions take precedence."""

from __future__ import annotations

import re

_PRODUCT = {
    "dashboard": ("dashboard", "仪表盘", "后台", "admin", "workbench", "工作台", "workspace"),
    "landing": ("landing", "落地页", "营销页", "官网", "官方网站", "official website", "marketing"),
    "ecommerce": ("电商", "商城", "shop", "store", "mall", "checkout"),
    "saas": ("saas", "软件服务", "platform", "平台"),
    "content": ("blog", "博客", "内容", "cms", "文档", "阅读", "文章", "wiki"),
}
_INDUSTRY = {
    "healthcare": ("医疗", "健康", "health", "medical", "care"),
    "fintech": ("金融", "支付", "财务", "对账", "结算", "bank", "fintech"),
    "education": ("教育", "培训", "education", "learning"),
    "legal": ("法律", "法务", "律师", "legal"),
    "government": ("政务", "government", "public"),
    "beauty": ("美容", "美业", "beauty", "spa", "wellness"),
}
_STYLE = {
    "minimal": ("极简", "简约", "minimal"),
    "professional": ("专业", "商务", "professional", "business"),
    "playful": ("活泼", "活力", "playful", "fun", "童趣"),
    "luxury": ("奢华", "高端", "premium", "luxury"),
}


def _match(text: str, groups: dict[str, tuple[str, ...]], fallback: str) -> str:
    for name, terms in groups.items():
        for term in terms:
            if term.isascii():
                if re.search(r"(?<![a-z])" + re.escape(term) + r"(?![a-z])", text.lower()):
                    return name
            elif term in text:
                return name
    return fallback


def product_type(text: str) -> str:
    return _match(text, _PRODUCT, "general")


def industry(text: str) -> str:
    return _match(text, _INDUSTRY, "general")


def style(text: str) -> str:
    return _match(text, _STYLE, "modern")


def intent(text: str, product: str) -> str:
    # An embedded help link or preview is not the primary task.
    if product == "dashboard":
        return "operate"
    if product == "landing":
        return "persuade"
    if re.search(
        r"画布|编辑器|工作室|白板|播放器|时间轴|\b(studio|canvas|editor|whiteboard|player|game)\b",
        text,
        re.I,
    ):
        return "experience"
    if product in {"saas", "ecommerce"}:
        return "operate"
    if product == "content" or re.search(
        r"文档|阅读|知识库|article|editorial|docs|wiki|blog", text, re.I
    ):
        return "read"
    if re.search(r"官网|落地页|website|showcase|pricing|营销页|转化", text, re.I):
        return "persuade"
    return "operate"


# Signals affect the order of candidate directions, never the acceptance criteria.
def art_signal(text: str, surface: str, tone: str) -> tuple[str, str]:
    if surface == "experience":
        return "precision-workspace", "画布、选区与可撤回操作需要持续可见"
    if surface == "read":
        return "editorial-swiss", "长文阅读依赖稳定的行宽、标题节奏和图文顺序"
    if surface == "operate":
        return "precision-workspace", "保留对象、操作范围和结果反馈，减少上下文切换"
    if tone == "playful" or re.search("玩具|儿童|手绘|插画|toy", text, re.I):
        return "playful-modular", "用形状与插画区分探索入口，避免装饰盖过操作"
    if re.search("档案|博物馆|展陈|历史|杂志|出版|archive|museum", text, re.I):
        return "editorial-swiss", "用图版、年份与出处组织阅读，避免等权卡片割裂叙事"
    if tone == "luxury" or re.search("手工|工艺|器物|陶瓷|陶器|静物|材质|craft", text, re.I):
        return "quiet-luxury", "让真实材质、比例和留白承担识别，减少覆盖实物的效果"
    return "", ""


def guidance(text: str, surface: str, direction: str) -> list[str]:
    """Short, self-contained guidance also works without a project knowledge tree."""
    lines = [
        "已有品牌、组件和已确认布局优先。候选可重组或另拟，解释对当前任务的收益和代价。",
        "用真实内容比较构图与交互路径，标出样例。没有来源的客户、指标、认证不展示。",
        "复核时指出具体页面、状态、证据和用户影响；优先修复阻碍操作的问题，审美意见单列。",
    ]
    if re.search(r"[\u4e00-\u9fff]", text):
        lines.append("实测中文标点避头尾、中西混排、字体回退、长标题与缩放，金额按位对齐。")
    if surface == "operate":
        lines.append("保持筛选、选区和键盘焦点；批量提交先说明影响范围，部分失败只重试失败项。")
    elif surface == "experience":
        lines.append("保持画布和时间位置，拖动提供可达替代，预览、提交与不可逆导出分开。")
    elif surface == "read":
        lines.append("检验目录跳转、图注和阅读位置恢复，浮层不可遮挡正文与焦点。")
    elif direction == "quiet-luxury":
        lines.append("给主物留出轮廓与文字安全区，约定光向、比例和窄屏裁切，缺图时降低装饰密度。")
    elif direction == "playful-modular":
        lines.append("以原创插画和形状建立主次；动效只提示状态变化，允许中断和减弱动态。")
    elif direction == "editorial-swiss":
        lines.append("按内容顺序组织图版、图注与年代，窄屏保持上下文和阅读顺序。")
    if re.search(r"(?<![a-z])(?:ai|agent|llm|rag)(?![a-z])|智能体|生成式|大模型", text, re.I):
        lines.extend(
            [
                "AI 建议标注来源和不确定性，区分生成中、等待确认、执行中、部分失败与已完成。",
                "生成界面仅引用已注册的组件和动作。执行前复核差异、范围和权限，未知动作拒绝执行。",
                "取消后核对实际生效项；超时先查询结果，避免重复提交。仅为可恢复操作提供撤销。",
            ]
        )
    return lines
