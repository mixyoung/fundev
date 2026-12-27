"""Portable normalization rules. No repository policy or shell commands are loaded."""

from __future__ import annotations

import json
import re
import tomllib
from dataclasses import dataclass, field
from pathlib import Path, PureWindowsPath
from typing import Annotated, Any, Literal

import yaml
from pydantic import BaseModel, ConfigDict, Field, StringConstraints, ValidationError

from .harness_principles import PRINCIPLES, stage_guidance
from .user_directories import ensure_plain_path

REGISTER = ".fundev/normalization.json"
COMMAND = "fundev quality --type normalization"
STAGES = {
    "requirements": (
        "需求",
        "同一受众只用一个规范名称，列明别名、业务规则及定义位置，验收场景引用同一需求编号。",
    ),
    "architecture": (
        "架构",
        "为接口、配置、阈值和业务行为指定唯一维护位置，标清引用方、派生方式及平台差异。",
    ),
    "design": (
        "设计系统",
        "有界面时从同一份设计令牌和组件定义生成预览、实现和导出，核对颜色、间距、状态和适用范围。",
    ),
    "code": (
        "代码",
        "改动前定位已有实现，复用公共入口。只改规范源并重新生成副本，独立实现需说明平台或语义差异。",
    ),
    "tests": (
        "测试",
        "按需求编号关联实现和测试。用独立预期检查正常与反例，修改规范源后验证全部消费者和副本，记录差异及理由。",
    ),
}
REVIEW = "相似行为是否应合并、术语语义及例外是否合理由人复核。静态引用不证明测试执行或用户批准。"


def guidance(*stages: str) -> str:
    return "\n".join(f"- {STAGES[k][0]}：{STAGES[k][1]}" for k in (stages or tuple(STAGES)))


def document_section(stage: str) -> str:
    return "\n\n" + stage_guidance(stage) + "\n\n## 归一性约束\n\n" + guidance(stage) + "\n"


def task_guidance(*stages: str) -> str:
    return " ".join(STAGES[stage][1] for stage in stages)


def example_register() -> dict[str, Any]:
    path = Path(__file__).with_name("templates") / "normalization.json"
    return Register.model_validate_json(path.read_bytes()).model_dump(exclude_none=True)


def handoff(stage: str = "", *, frontend: bool = True) -> str:
    scopes = {
        "baseline": ("architecture",),
        "research": ("requirements",),
        "docs": ("requirements", "architecture", "design"),
        "docs_confirm": ("requirements",),
        "spec": ("architecture", "tests"),
        "frontend": ("design", "code"),
        "preview_confirm": ("design",),
        "backend": ("code",),
        "quality": ("tests",),
        "delivery": ("tests",),
        "build_fullstack": ("design", "code"),
        "polish": ("design", "tests"),
    }
    selected = [
        k
        for k in scopes.get(stage, tuple(STAGES) if not stage else ())
        if frontend or k != "design"
    ]
    if not selected:
        return ""
    return (
        "## 归一性原则\n\n"
        + (PRINCIPLES["normalization"] + "\n" if not stage else "")
        + guidance(*selected)
        + "\n"
        f"- 在当前阶段落实适用项，在已有文档中指明规范源、消费者和验证位置。"
        f"可在 {REGISTER} 登记可机检的关系，运行 {COMMAND} 核对。"
        "未登记或未核对的范围须明确说明，不得自动算作通过。" + REVIEW
    )


Text = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=512)]


class _Strict(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)


class _Rule(_Strict):
    id: Text
    source: Text


class _Term(_Rule):
    kind: Literal["term"]
    name: Text
    aliases: list[Text] = Field(min_length=1, max_length=64)
    files: list[Text] = Field(min_length=1, max_length=256)


class _Copies(_Rule):
    kind: Literal["fact", "template"]
    targets: list[Text] = Field(min_length=1, max_length=256)


class _Behavior(_Rule):
    kind: Literal["behavior"]
    requirement: Text
    architecture: Text
    tests: list[Text] = Field(min_length=1, max_length=256)
    design: Text | None = None


class _Exception(_Strict):
    rule: Text
    target: Text
    reason: Text


class Register(_Strict):
    version: Literal[1]
    rules: list[Annotated[_Term | _Copies | _Behavior, Field(discriminator="kind")]] = Field(
        min_length=1, max_length=256
    )
    exceptions: list[_Exception] = Field(default_factory=list, max_length=256)


@dataclass
class Report:
    findings: list[dict[str, str]] = field(default_factory=list)
    checks: list[dict[str, Any]] = field(default_factory=list)
    exceptions: list[dict[str, str]] = field(default_factory=list)
    dependencies: set[Path] = field(default_factory=set)

    @property
    def status(self) -> str:
        if any(item["status"] == "blocked" for item in self.findings):
            return "blocked"
        if self.findings:
            return "failed"
        return "checked" if self.checks else "unregistered"

    @property
    def summary(self) -> str:
        labels = {
            "blocked": "检查受阻",
            "failed": "存在冲突",
            "checked": "已核对声明范围",
            "unregistered": "无可机检关系，需人工复核",
        }
        return (
            f"{labels[self.status]} · 检查 {len(self.checks)} 条 · "
            f"问题 {len(self.findings)} 项 · 例外 {len(self.exceptions)} 项"
        )

    def issue(self, rule: str, path: str, message: str, *, blocked: bool = False) -> None:
        self.findings.append(
            {
                "rule": rule,
                "path": path,
                "message": message,
                "status": "blocked" if blocked else "failed",
            }
        )

    def to_dict(self) -> dict[str, Any]:
        return {
            "status": self.status,
            "register": REGISTER,
            "command": COMMAND,
            "summary": self.summary,
            "checks": self.checks,
            "findings": self.findings,
            "exceptions": self.exceptions,
            "review": REVIEW,
            "stages": [{"id": k, "name": v[0], "guidance": v[1]} for k, v in STAGES.items()],
        }

    def markdown(self) -> str:
        rows = ["## 归一性核对", "", self.summary, ""]
        rows.extend(f"- {i['rule']} · {i['path']} · {i['message']}" for i in self.findings)
        rows.extend(f"- 例外 {e['rule']} · {e['target']} · {e['reason']}" for e in self.exceptions)
        for check in self.checks:
            refs = [
                check.get("requirement"),
                check.get("architecture"),
                check.get("design"),
                check["source"],
                *check.get("targets", []),
                *check.get("tests", []),
            ]
            rows.append(f"- {check['rule']} · " + " → ".join(x for x in refs if x))
        if self.status == "unregistered":
            rows.extend(
                ["", f"按实际项目建立 {REGISTER}。查看示例：{COMMAND} --example。", guidance()]
            )
        rows.extend(["", REVIEW, "", f"复核命令 {COMMAND}"])
        return "\n".join(rows)


def _unique(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("重复字段")
        result[key] = value
    return result


def _json(raw: bytes) -> Any:
    return json.loads(raw.decode("utf-8-sig"), object_pairs_hook=_unique)


def _yaml(text: str) -> Any:
    class UniqueLoader(yaml.SafeLoader):
        def construct_mapping(self, node: Any, deep: bool = False) -> dict[Any, Any]:
            return _unique(self.construct_pairs(node, deep=deep))

    loader = UniqueLoader(text)
    try:
        return loader.get_single_data()
    finally:
        loader.dispose()


_BAD = (
    OSError,
    ValueError,
    TypeError,
    KeyError,
    IndexError,
    OverflowError,
    RecursionError,
    yaml.YAMLError,
)


class _Input:
    def __init__(self, root: Path, report: Report):
        self.root = root
        self.report = report
        self.cache: dict[Path, bytes] = {}
        self.remaining = 32 * 1024 * 1024

    def read(self, name: str, *, optional: bool = False) -> bytes:
        path = Path(name)
        if (
            not name
            or "\\" in name
            or ":" in name
            or PureWindowsPath(name).anchor
            or ".." in path.parts
            or "\0" in name
            or path.as_posix() != name
        ):
            raise ValueError("必须使用项目内相对路径")
        path = self.root / path
        ensure_plain_path(path)
        resolved = path.resolve()
        if not resolved.is_relative_to(self.root):
            raise ValueError("路径越界")
        if resolved in self.cache:
            return self.cache[resolved]
        if optional and not resolved.exists():
            return b""
        if not resolved.is_file() or resolved.stat().st_size > min(4 * 1024 * 1024, self.remaining):
            raise ValueError("文件缺失或过大")
        raw = resolved.read_bytes()
        self.cache[resolved] = raw
        self.remaining -= len(raw)
        self.report.dependencies.add(resolved)
        return raw

    def anchor(self, ref: str) -> None:
        name, _, anchor = ref.partition("#")
        if not anchor.strip() or anchor not in self.read(name).decode("utf-8-sig"):
            raise ValueError("引用锚点缺失")

    def fact(self, ref: str) -> str:
        name, _, pointer = ref.partition("#")
        raw = self.read(name)
        suffix = Path(name).suffix.lower()
        value: Any
        if suffix == ".json":
            value = _json(raw)
        elif suffix in {".yml", ".yaml"}:
            value = _yaml(raw.decode("utf-8-sig"))
        elif suffix == ".toml":
            value = tomllib.loads(raw.decode("utf-8-sig"))
        else:
            raise ValueError("不支持该配置格式")
        if not pointer.startswith("/") or re.search(r"~(?![01])", pointer):
            raise ValueError("需要 JSON Pointer")
        for part in pointer[1:].split("/"):
            key = part.replace("~1", "/").replace("~0", "~")
            if isinstance(value, dict):
                value = value[key]
            elif isinstance(value, list) and re.fullmatch(r"0|[1-9]\d*", key):
                value = value[int(key)]
            else:
                raise ValueError("找不到字段")
        if not isinstance(value, (bool, int, float, str)):
            raise ValueError("事实必须为标量")
        return json.dumps(value, allow_nan=False)


def _inspect_rules(reg: Register, files: _Input, report: Report) -> None:
    ids: set[str] = set()
    owners: set[tuple[str, str]] = set()
    exceptions = {(item.rule, item.target): item.reason for item in reg.exceptions}
    if len(exceptions) != len(reg.exceptions):
        report.issue("register", REGISTER, "重复的例外声明")
    sources = {(r.kind, r.source) for r in reg.rules}
    for rule in reg.rules:
        if rule.id in ids:
            report.issue(rule.id, REGISTER, "同一编号只能有一个规范来源")
        ids.add(rule.id)
        row: dict[str, Any] = {"rule": rule.id, "kind": rule.kind, "source": rule.source}
        if isinstance(rule, _Behavior):
            row.update(
                requirement=rule.requirement,
                architecture=rule.architecture,
                design=rule.design,
                tests=rule.tests,
            )
        elif isinstance(rule, _Term):
            row.update(name=rule.name, targets=rule.files)
        else:
            row.update(targets=rule.targets)
        report.checks.append(row)
        ref = rule.source
        try:
            if isinstance(rule, _Behavior):
                if rule.source in rule.tests:
                    report.issue(rule.id, rule.source, "实现不能充当自己的测试")
                for ref in (
                    rule.requirement,
                    rule.architecture,
                    *([rule.design] if rule.design else []),
                    rule.source,
                    *rule.tests,
                ):
                    files.anchor(ref)
                continue
            if isinstance(rule, _Term):
                if rule.name in rule.aliases:
                    report.issue(rule.id, ref, "规范名称不能同时列为别名")
                if rule.name not in files.read(ref).decode("utf-8-sig"):
                    report.issue(rule.id, ref, "定义文件缺少规范名称")
                refs = list(dict.fromkeys([rule.source, *rule.files]))
                expected: str | bytes = ""
            else:
                expected = files.fact(ref) if rule.kind == "fact" else files.read(ref)
                refs = rule.targets
            for ref in refs:
                if isinstance(rule, _Term):
                    lines = files.read(ref).decode("utf-8-sig").splitlines()
                    hit = next(
                        (
                            i
                            for i, line in enumerate(lines, 1)
                            if any(a in line for a in rule.aliases)
                        ),
                        None,
                    )
                    mismatch = bool(hit)
                    problem = f"第 {hit} 行使用别名，应使用「{rule.name}」"
                else:
                    key = (rule.kind, ref)
                    if key in owners or key in sources:
                        report.issue(rule.id, ref, "副本不能重复登记或再作为规范来源")
                    owners.add(key)
                    actual = files.fact(ref) if rule.kind == "fact" else files.read(ref)
                    mismatch = actual != expected
                    problem = f"与规范来源 {rule.source} 不一致"
                reason = exceptions.pop((rule.id, ref), None) if ref != rule.source else None
                if reason:
                    report.exceptions.append({"rule": rule.id, "target": ref, "reason": reason})
                elif mismatch:
                    report.issue(rule.id, ref, problem)
        except _BAD:
            report.issue(
                rule.id, ref, "无法核对文件、字段或锚点，请检查路径、内容与格式", blocked=True
            )
    for rule_id, target in exceptions:
        report.issue(rule_id, target, "例外没有匹配的有效消费方", blocked=True)


def _inspect_design(contract: dict[str, Any], ref: str, report: Report) -> None:
    """Only compare values owned by an applied design. Older hand-written contracts vary."""
    from .design.generator import DesignSystem
    from .design.semantics import COLORS, DENSITY

    if "fundev_workspace" not in contract:
        return
    report.checks.append(
        {"rule": "design.tokens", "kind": "design", "source": ref + "#/fundev_workspace"}
    )
    decision = contract["fundev_workspace"]
    tokens = decision["tokens"]
    selection = decision["selection"]
    system = contract["generated_design_system"]

    def compare(source: Any, target: Any, path: str) -> None:
        if type(source) is not type(target) or source != target:
            report.issue(
                "design.tokens",
                f"{ref}#/{path}",
                "与已应用的设计决定不一致，请重新核对令牌及其派生物",
            )

    compare(selection["radius"], tokens["radius"], "fundev_workspace/tokens/radius")
    density = DENSITY[selection["density"]]
    compare(density["row"], tokens["row"], "fundev_workspace/tokens/row")
    compare(density["level"], contract["information_density"], "information_density")
    compare(
        selection["reference"],
        contract["analysis"]["design_inspiration_slug"],
        "analysis/design_inspiration_slug",
    )
    compare(
        selection["reference"],
        contract["selected_design_reference"]["slug"],
        "selected_design_reference/slug",
    )
    compare(selection["intent"], contract["surface_intent"], "surface_intent")
    compare(selection["palette"], contract["color_palette"]["name"], "color_palette/name")
    compare(tokens["colors"]["surface"], contract["color_palette"]["card"], "color_palette/card")
    for key, val in selection.get("overrides", {}).items():
        compare(val, tokens["colors"][key], f"fundev_workspace/tokens/colors/{key}")
    for key in COLORS:
        val = tokens["colors"][key]
        compare(val, contract["color_palette"][key], f"color_palette/{key}")
        compare(val, system["colors"][key], f"generated_design_system/colors/{key}")
    for key in ("heading", "body", "accent"):
        val = tokens["font"][key]
        compare(val, contract["typography_preset"][key], f"typography_preset/{key}")
        compare(val, system["typography"][key], f"generated_design_system/typography/{key}")
    compare(f"{tokens['row']}px", system["spacing"]["row"], "generated_design_system/spacing/row")
    for key in ("element", "lg"):
        compare(
            f"{tokens['radius']}px", system["radius"][key], f"generated_design_system/radius/{key}"
        )
    # Use the same renderer as the production exporter. Property order is not significant.
    ds = DesignSystem(
        name="",
        description="",
        **{
            k: system.get(k, {})
            for k in ("colors", "typography", "spacing", "radius", "shadows", "animations")
        },
    )
    rendered = contract["design_tokens"]
    compare(
        ds.to_tailwind_config(),
        json.loads(rendered["tailwind_theme"]),
        "design_tokens/tailwind_theme",
    )

    def variables(css: str) -> dict[str, str]:
        return _unique(re.findall(r"(?m)^\s*(--[\w-]+):\s*(.*?);\s*$", css))

    compare(
        variables(ds.to_css_variables()),
        variables(rendered["css_variables"]),
        "design_tokens/css_variables",
    )


def inspect_project(
    project_dir: Path, *, prefix: str | None = None, frontend: bool | None = None
) -> Report:
    """Inspect only explicit project declarations and the current design, never historical scans."""
    from .artifact_utils import resolve_current_artifact_prefix
    from .config import ConfigManager
    from .design.semantics import START

    root = project_dir.resolve()
    report = Report()
    files = _Input(root, report)
    try:
        raw = files.read(REGISTER, optional=True)
        if raw or root / REGISTER in report.dependencies:
            if len(raw) > 256 * 1024:
                raise ValueError("登记过大")
            obj = _json(raw)
            if not isinstance(obj, dict) or type(obj.get("version")) is not int:
                raise ValueError("登记版本无效")
            reg = Register.model_validate(obj)
            _inspect_rules(reg, files, report)
    except ValidationError as exc:
        bad = exc.errors(include_input=False, include_context=False, include_url=False)[0]
        report.issue(
            "register", REGISTER, "无效的规则声明：" + ".".join(map(str, bad["loc"])), blocked=True
        )
    except _BAD:
        report.issue("register", REGISTER, "登记不可读、重复定义或格式错误", blocked=True)

    path = "fundev.yaml"
    try:
        if frontend is None or prefix is None:
            ensure_plain_path(root / "fundev.yaml")
            config = ConfigManager(root).config
            if frontend is None:
                frontend = str(config.frontend or "").lower().strip() not in ("", "none")
            if prefix is None:
                prefix = resolve_current_artifact_prefix(
                    root, configured_name=config.name, fallback_name=root.name
                )
        if frontend:
            path = f"output/{prefix}-uiux.md"
            applied = START.encode() in files.read(path, optional=True)
            path = f"output/{prefix}-ui-contract.json"
            raw = files.read(path, optional=True)
            if raw or root / path in report.dependencies:
                data = _json(raw)
                if not isinstance(data, dict):
                    raise ValueError("无效界面约束")
                if applied and "fundev_workspace" not in data:
                    raise ValueError("缺少已应用设计决定")
                _inspect_design(data, path, report)
            elif applied:
                report.issue(
                    "design.tokens", path, "界面文档已有设计决定，缺少对应的约束文件", blocked=True
                )
    except (*_BAD, AttributeError):
        report.issue("design.tokens", path, "无法核对当前设计约束或生成物", blocked=True)
    for item, original in files.cache.items():
        try:
            ensure_plain_path(item)
            if item.stat().st_size == len(original) and item.read_bytes() == original:
                continue
        except (OSError, ValueError):
            pass
        report.issue(
            "inputs",
            item.relative_to(root).as_posix(),
            "检查期间输入发生变化，请重试",
            blocked=True,
        )
    return report
