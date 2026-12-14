"""
需求追溯矩阵生成器

开发：Excellent（11964948@qq.com）
功能：将 proposal.md / spec.md 中的 SHALL/MUST/SHOULD/MAY 需求与代码实现、测试关联
作用：生成可审计的追溯矩阵与验收检查清单，受 Gauge/Cucumber BDD 理念启发
创建时间：2025-12-30
"""

from __future__ import annotations

import io
import re
import tokenize
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path

from ..reviewers.js_lexical import mask_js_noncode
from ..reviewers.source_inventory import inventory_for, source_scan_scope
from .manager import ChangeManager


@dataclass
class TracedRequirement:
    """追溯需求条目"""

    id: str  # REQ-001
    text: str  # 原始需求描述
    priority: str  # SHALL/MUST/SHOULD/MAY
    source: str  # 来源文件和行号
    status: str = "uncovered"  # covered/uncovered/partial
    implementations: list[str] = field(default_factory=list)  # 相关代码文件
    tests: list[str] = field(default_factory=list)  # 相关测试文件
    verification: str = ""  # 验证方式
    tasks: list[str] = field(default_factory=list)

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "text": self.text,
            "priority": self.priority,
            "source": self.source,
            "status": self.status,
            "implementations": self.implementations,
            "tests": self.tests,
            "verification": self.verification,
            "tasks": self.tasks,
        }


@dataclass
class TraceabilityMatrix:
    """追溯矩阵"""

    change_id: str
    requirements: list[TracedRequirement] = field(default_factory=list)
    generated_at: str = ""

    @property
    def coverage_rate(self) -> float:
        """需求覆盖率 (0-100)"""
        if not self.requirements:
            return 0.0
        covered = sum(1 for r in self.requirements if r.status == "covered")
        return (covered / len(self.requirements)) * 100

    @property
    def shall_coverage(self) -> float:
        """SHALL/MUST 需求覆盖率 (0-100)"""
        shall_reqs = [r for r in self.requirements if r.priority in ("SHALL", "MUST")]
        if not shall_reqs:
            return 100.0
        covered = sum(1 for r in shall_reqs if r.status == "covered")
        return (covered / len(shall_reqs)) * 100

    @property
    def total_count(self) -> int:
        return len(self.requirements)

    @property
    def covered_count(self) -> int:
        return sum(1 for r in self.requirements if r.status == "covered")

    @property
    def partial_count(self) -> int:
        return sum(1 for r in self.requirements if r.status == "partial")

    @property
    def uncovered_count(self) -> int:
        return sum(1 for r in self.requirements if r.status == "uncovered")

    def to_markdown(self) -> str:
        """生成 Markdown 追溯矩阵"""
        lines: list[str] = []
        lines.append(f"# 需求追溯矩阵: {self.change_id}")
        lines.append("")
        lines.append(f"> 生成时间: {self.generated_at}")
        lines.append("")

        # 总览
        lines.append("## 静态关联覆盖率（未验证测试结果与业务验收）")
        lines.append("")
        lines.append("| 指标 | 值 |")
        lines.append("|------|-----|")
        lines.append(f"| 总需求数 | {self.total_count} |")
        lines.append(f"| 已覆盖 | {self.covered_count} |")
        lines.append(f"| 部分覆盖 | {self.partial_count} |")
        lines.append(f"| 未覆盖 | {self.uncovered_count} |")
        lines.append(f"| 总覆盖率 | {self.coverage_rate:.1f}% |")
        lines.append(f"| SHALL/MUST 覆盖率 | {self.shall_coverage:.1f}% |")
        lines.append("")

        # 详细矩阵
        lines.append("## 追溯详情")
        lines.append("")
        lines.append("| ID | 优先级 | 需求描述 | 关联任务 | 状态 | 实现文件 | 测试文件 |")
        lines.append("|-----|--------|----------|----------|------|----------|----------|")
        for req in self.requirements:
            status_icon = {"covered": "ok", "partial": "~", "uncovered": "--"}.get(req.status, "--")
            impl_str = ", ".join(req.implementations[:3]) or "-"
            test_str = ", ".join(req.tests[:3]) or "-"
            text_short = req.text[:60] + "..." if len(req.text) > 60 else req.text
            lines.append(
                f"| {req.id} | {req.priority} | {text_short} "
                f"| {', '.join(req.tasks) or '-'} | {status_icon} | {impl_str} | {test_str} |"
            )
        lines.append("")

        # 未覆盖需求清单
        uncovered = [r for r in self.requirements if r.status == "uncovered"]
        if uncovered:
            lines.append("## 未覆盖需求")
            lines.append("")
            for req in uncovered:
                lines.append(f"- **{req.id}** [{req.priority}]: {req.text}")
                lines.append(f"  - 来源: {req.source}")
            lines.append("")

        return "\n".join(lines)

    def to_dict(self) -> dict:
        return {
            "change_id": self.change_id,
            "generated_at": self.generated_at,
            "coverage_rate": round(self.coverage_rate, 1),
            "shall_coverage": round(self.shall_coverage, 1),
            "total": self.total_count,
            "covered": self.covered_count,
            "partial": self.partial_count,
            "uncovered": self.uncovered_count,
            "requirements": [r.to_dict() for r in self.requirements],
        }


_REQUIREMENT_PATTERN = re.compile(
    r"^(.*?)(?:\b(SHALL|MUST|SHOULD|MAY)\b\s+|(必须|不得|应当)\s*)(.+)$", re.I
)
_CHINESE_PRIORITY = {"必须": "MUST", "不得": "MUST", "应当": "SHOULD"}
_REQ_HEADING_PATTERN = re.compile(r"^###\s+(?:Requirement|需求)[:：]\s*(.+)$", re.I)
_REQ_ID = re.compile(r"^(?:(?:[-*]|\d+\.)\s+)?[`\[*]*([A-Za-z][A-Za-z0-9_-]*-\d+)(?![A-Za-z0-9_-])")
_CODE_EXTENSIONS = {".py", ".js", ".ts", ".jsx", ".tsx", ".go", ".rs", ".java"}


def explicit_requirement_id(text: str) -> str:
    match = _REQ_ID.match(text)
    return match[1] if match else ""


def searchable_code(path: Path, content: str) -> str:
    """Ignore comments and string literals. This is static evidence only."""
    if path.suffix == ".py":
        try:
            tokens = tokenize.generate_tokens(io.StringIO(content).readline)
            return tokenize.untokenize(
                (
                    token._replace(string="")
                    if token.type in (tokenize.COMMENT, tokenize.STRING)
                    else token
                )
                for token in tokens
            )
        except (SyntaxError, tokenize.TokenError, ValueError):
            return ""
    if path.suffix in _CODE_EXTENSIONS:
        return mask_js_noncode(content)[0]
    return content


def _is_test(path: Path) -> bool:
    return (
        any(part in {"test", "tests", "__tests__"} for part in path.parts[:-1])
        or path.name.startswith("test_")
        or path.stem.endswith(("_test", ".test", ".spec", "Test", "Tests"))
    )


def _extract_keywords(text: str) -> list[str]:
    """从需求文本中提取搜索关键词"""
    # 去掉常见停用词，提取有意义的词
    stop_words = {
        "the",
        "a",
        "an",
        "is",
        "are",
        "was",
        "were",
        "be",
        "been",
        "being",
        "have",
        "has",
        "had",
        "do",
        "does",
        "did",
        "will",
        "would",
        "could",
        "should",
        "may",
        "might",
        "shall",
        "must",
        "can",
        "need",
        "to",
        "of",
        "in",
        "for",
        "on",
        "with",
        "at",
        "by",
        "from",
        "as",
        "into",
        "through",
        "and",
        "or",
        "but",
        "not",
        "no",
        "all",
        "any",
        "each",
        "every",
        "that",
        "this",
        "it",
        "its",
        "their",
        "them",
        "they",
        "he",
        "she",
        "we",
        "you",
        "able",
        "when",
        "if",
        "then",
        "than",
        "also",
        "just",
        "only",
        "both",
    }
    words = re.findall(r"[a-zA-Z_][a-zA-Z0-9_]{2,}", text.lower())
    return list(dict.fromkeys(w for w in words if w not in stop_words))


class RequirementTracer:
    """需求追溯器"""

    def __init__(self, project_dir: Path | str):
        self.project_dir = Path(project_dir).resolve()
        self.changes_dir = self.project_dir / ".fundev" / "changes"

    def extract_requirements(self, change_id: str) -> list[TracedRequirement]:
        """Keep source IDs and reserve synthetic numbers for legacy unnumbered rows."""
        root = ChangeManager(self.project_dir).get_change_path(change_id)
        requirements: list[TracedRequirement] = []
        files = [root / "proposal.md", *sorted((root / "specs").rglob("spec.md"))]
        for path in files:
            if not path.is_file():
                continue
            heading = ""
            in_fence = False
            for number, raw in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
                line = raw.strip()
                if line.startswith(("```", "~~~")):
                    in_fence = not in_fence
                if in_fence:
                    continue
                if line.startswith("#"):
                    title = _REQ_HEADING_PATTERN.match(line)
                    heading = title[1] if title else ""
                    continue
                match = _REQUIREMENT_PATTERN.match(line)
                if not match or re.match(
                    r"^[-*]?\s*(GIVEN|WHEN|THEN|前置条件|触发条件|预期结果)\b", line, re.I
                ):
                    continue
                prefix, english, chinese, body = match.groups()
                priority = english.upper() if english else _CHINESE_PRIORITY[chinese]
                text = line if chinese else f"{prefix.strip()} {body.strip()}".strip()
                if heading and heading not in text:
                    text = f"[{heading}] {text}"
                requirements.append(
                    TracedRequirement(
                        id=explicit_requirement_id(heading)
                        or explicit_requirement_id(prefix.strip()),
                        text=text,
                        priority=priority,
                        source=f"{path.relative_to(root).as_posix()}:{number}",
                    )
                )

        reserved = {r.id for r in requirements if r.id}
        counter = 0
        for req in requirements:
            if not req.id:
                counter += 1
                while f"REQ-{counter:03d}" in reserved:
                    counter += 1
                req.id = f"REQ-{counter:03d}"
        return requirements

    def _trace_files(
        self, requirements: list[TracedRequirement], *, tests: bool
    ) -> list[TracedRequirement]:
        if not requirements:
            return requirements
        inventory = inventory_for(self.project_dir)
        files = {}
        for path in inventory.select(_CODE_EXTENSIONS, frozenset({".tox"})):
            relative = path.relative_to(self.project_dir)
            if _is_test(relative) == tests:
                files[relative.as_posix()] = searchable_code(
                    path, inventory.read_text(path)
                ).lower()
        for req in requirements:
            keywords = _extract_keywords(_REQ_ID.sub("", req.text))
            # Only original references can link an identifier such as test_pay_042.
            ref = None
            if explicit_requirement_id(req.text) == req.id:
                symbol = re.escape(req.id.lower().replace("-", "_"))
                ref = re.compile(rf"(?<![a-z0-9]){symbol}(?![a-z0-9])")
            matches = [
                path
                for path, content in files.items()
                if (ref and ref.search(content))
                or sum(kw in content for kw in keywords) >= max(2, len(keywords) // 3)
            ]
            if tests:
                req.tests = sorted(matches)[:10]
            else:
                req.implementations = sorted(matches)[:10]
        return requirements

    def trace_to_code(self, requirements: list[TracedRequirement]) -> list[TracedRequirement]:
        return self._trace_files(requirements, tests=False)

    def trace_to_tests(self, requirements: list[TracedRequirement]) -> list[TracedRequirement]:
        return self._trace_files(requirements, tests=True)

    def _update_status(self, requirements: list[TracedRequirement]) -> list[TracedRequirement]:
        """根据实现和测试追溯结果更新覆盖状态"""
        for req in requirements:
            has_impl = len(req.implementations) > 0
            has_tests = len(req.tests) > 0
            if has_impl and has_tests:
                req.status = "covered"
                req.verification = "静态关联到实现和测试，未验证执行结果与业务验收"
            elif has_impl or has_tests:
                req.status = "partial"
                if has_impl:
                    req.verification = "仅关联到实现文件"
                else:
                    req.verification = "仅关联到测试文件"
            else:
                req.status = "uncovered"
                req.verification = "未找到相关实现或测试"
        return requirements

    def generate_matrix(self, change_id: str) -> TraceabilityMatrix:
        """生成完整追溯矩阵"""
        requirements = self.extract_requirements(change_id)
        with source_scan_scope(self.project_dir):
            self.trace_to_code(requirements)
            self.trace_to_tests(requirements)
        requirements = self._update_status(requirements)

        task_file = self.changes_dir / change_id / "tasks.md"
        if task_file.is_file():
            tasks = ChangeManager(self.project_dir)._parse_tasks(
                task_file.read_text(encoding="utf-8")
            )
            for req in requirements:
                if explicit_requirement_id(req.text) == req.id:
                    req.tasks = [
                        task.id for task in tasks if f"{change_id}::{req.id}" in task.spec_refs
                    ]
        return TraceabilityMatrix(
            change_id=change_id,
            requirements=requirements,
            generated_at=datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC"),
        )

    def generate_acceptance_checklist(self, change_id: str) -> str:
        """从需求自动生成验收检查清单"""
        requirements = self.extract_requirements(change_id)
        if not requirements:
            return f"# 验收检查清单: {change_id}\n\n> 未提取到 SHALL/MUST/SHOULD/MAY 需求。\n"

        lines: list[str] = []
        lines.append(f"# 验收检查清单: {change_id}")
        lines.append("")
        lines.append(
            f"> 自动生成于: " f"{datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M:%S UTC')}"
        )
        lines.append(f"> 总需求数: {len(requirements)}")
        lines.append("")

        # 按优先级分组
        priority_order = ["SHALL", "MUST", "SHOULD", "MAY"]
        for priority in priority_order:
            group = [r for r in requirements if r.priority == priority]
            if not group:
                continue
            lines.append(f"## {priority} 需求 ({len(group)} 项)")
            lines.append("")
            for req in group:
                lines.append(f"- [ ] **{req.id}**: {req.text}")
                lines.append(f"  - 来源: `{req.source}`")
                lines.append("  - 验证方式: _待填写_")
                lines.append("  - 验收结果: _待填写_")
            lines.append("")

        lines.append("## 签核")
        lines.append("")
        lines.append("- [ ] 开发确认所有 SHALL/MUST 需求已实现")
        lines.append("- [ ] 测试确认所有 SHALL/MUST 需求已验证")
        lines.append("- [ ] 产品确认验收通过")
        lines.append("")

        return "\n".join(lines)

    def generate_governance_report(self) -> str:
        """生成治理总报告，汇总所有变更的追溯情况"""
        if not self.changes_dir.exists():
            return "# 治理报告\n\n> 未找到 .fundev/changes/ 目录。\n"

        lines: list[str] = []
        lines.append("# Fundev 治理总报告")
        lines.append("")
        lines.append(
            f"> 生成时间: " f"{datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M:%S UTC')}"
        )
        lines.append("")

        change_dirs = sorted(
            [d for d in self.changes_dir.iterdir() if d.is_dir() and not d.name.startswith(".")],
            key=lambda d: d.stat().st_mtime,
            reverse=True,
        )

        if not change_dirs:
            lines.append("> 暂无活跃变更。")
            return "\n".join(lines)

        lines.append("## 变更总览（仅统计静态关联，未验证测试结果与业务验收）")
        lines.append("")
        lines.append("| 变更 ID | 需求数 | 覆盖率 | SHALL 覆盖率 | 未覆盖 |")
        lines.append("|---------|--------|--------|-------------|--------|")

        all_matrices: list[TraceabilityMatrix] = []
        for change_dir in change_dirs:
            matrix = self.generate_matrix(change_dir.name)
            all_matrices.append(matrix)
            lines.append(
                f"| {matrix.change_id} | {matrix.total_count} "
                f"| {matrix.coverage_rate:.1f}% "
                f"| {matrix.shall_coverage:.1f}% "
                f"| {matrix.uncovered_count} |"
            )
        lines.append("")

        # 汇总统计
        total_reqs = sum(m.total_count for m in all_matrices)
        total_covered = sum(m.covered_count for m in all_matrices)
        total_uncovered = sum(m.uncovered_count for m in all_matrices)
        overall_rate = (total_covered / total_reqs * 100) if total_reqs > 0 else 0.0

        lines.append("## 汇总")
        lines.append("")
        lines.append(f"- 活跃变更数: {len(all_matrices)}")
        lines.append(f"- 总需求数: {total_reqs}")
        lines.append(f"- 已覆盖: {total_covered}")
        lines.append(f"- 未覆盖: {total_uncovered}")
        lines.append(f"- 整体覆盖率: {overall_rate:.1f}%")
        lines.append("")

        # 高风险条目
        high_risk = []
        for matrix in all_matrices:
            for req in matrix.requirements:
                if req.priority in ("SHALL", "MUST") and req.status == "uncovered":
                    high_risk.append((matrix.change_id, req))

        if high_risk:
            lines.append("## 高风险: 未覆盖的 SHALL/MUST 需求")
            lines.append("")
            for change_id, req in high_risk:
                lines.append(f"- **[{change_id}] {req.id}** [{req.priority}]: {req.text}")
                lines.append(f"  - 来源: `{req.source}`")
            lines.append("")

        return "\n".join(lines)
