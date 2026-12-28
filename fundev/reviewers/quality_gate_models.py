"""Shared quality-gate result models."""

from dataclasses import dataclass
from enum import Enum
from typing import TypedDict


class CheckStatus(Enum):
    """检查状态"""

    PASSED = "passed"
    FAILED = "failed"
    WARNING = "warning"
    BLOCKED = "blocked"
    NOT_APPLICABLE = "not_applicable"
    UNVERIFIED = "unverified"
    INFORMATION = "information"


@dataclass
class QualityCheck:
    """质量检查项"""

    name: str
    category: str  # documentation, security, performance, testing, code_quality
    description: str
    status: CheckStatus
    score: int  # 0-100
    weight: float = 1.0  # 权重，用于计算加权总分
    details: str = ""
    evidence: str = ""
    action: str = ""

    @property
    def scored(self) -> bool:
        if self.weight <= 0 or self.status in {
            CheckStatus.NOT_APPLICABLE,
            CheckStatus.INFORMATION,
            CheckStatus.UNVERIFIED,
        }:
            return False
        if self.category in {
            "cross_review",
            "external_review_advisory",
            "normalization",
            "task_acceptance",
            "knowledge_base",
        }:
            return False
        return self.category != "validation_rules" or self.status == CheckStatus.FAILED

    @property
    def status_label(self) -> str:
        return {
            CheckStatus.PASSED: "通过",
            CheckStatus.FAILED: "失败",
            CheckStatus.WARNING: "需关注",
            CheckStatus.BLOCKED: "受阻（BLOCKED）",
            CheckStatus.NOT_APPLICABLE: "不适用",
            CheckStatus.UNVERIFIED: "未验证",
            CheckStatus.INFORMATION: "仅供参考",
        }[self.status]

    def breakdown(self, total_weight: float) -> dict[str, object]:
        share = self.weight / total_weight if self.scored and total_weight else 0.0
        action = self.action or {
            "documentation": "按详情核对版本、核心文档和验收条件。",
            "security": "运行 fundev quality --type redteam，修复风险后重查。",
            "performance": "核对本次性能审查发现并复测。",
            "testing": "核对本次测试的执行记录、覆盖范围和失败原因。",
            "component": "在当前代码版本上验证对应组件并保留原始测试报告。",
        }.get(self.category, "按详情检查来源，修复后重新验证。")
        return {
            "name": self.name,
            "category": self.category,
            "description": self.description,
            "status": self.status.value,
            "status_label": self.status_label,
            "score": self.score,
            "weight": self.weight,
            "scored": self.scored,
            "details": self.details,
            "evidence": self.evidence,
            "action": (
                action
                if self.status
                not in {CheckStatus.PASSED, CheckStatus.INFORMATION, CheckStatus.NOT_APPLICABLE}
                else ""
            ),
            "contribution": round(self.score * share, 4) if self.scored else None,
            "lost_points": round((100 - self.score) * share, 4) if self.scored else None,
        }


class HostProfileMetrics(TypedDict):
    label: str
    overall_score: float
    ready_hosts: int
    total_hosts: int
    bounded_score: int
