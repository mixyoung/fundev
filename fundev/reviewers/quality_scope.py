"""Resolve one evaluation target and verify component evidence without running project code."""

from __future__ import annotations

import json
import tomllib
from pathlib import Path
from typing import Any

from ..artifact_utils import (
    resolve_active_change_id,
    resolve_work_item_identity,
    sanitize_artifact_name,
)
from ..evidence_identity import build_evidence_identity, evidence_identity_matches
from ..extensions.builtins.fresh_verification import parse_junit_summary
from ..user_directories import ensure_plain_path
from .quality_gate_models import CheckStatus, QualityCheck

METHOD = "scope-v2"
COMPONENT_NAMES = {
    "cli": "命令行",
    "api": "服务接口",
    "web": "内置 Web 控制台",
    "plugins": "宿主插件",
}


def quality_target(root: Path, configured_name: str) -> tuple[str, str, bool, bool]:
    identity = resolve_work_item_identity(root)
    active = resolve_active_change_id(root) if identity.legacy else identity.work_item_id
    name = sanitize_artifact_name(active or configured_name or root.name)
    return name, active, identity.valid, identity.binding_status == "pre_spec"


def components(root: Path, platform: str) -> dict[str, str]:
    """Detect packaged surfaces using their own entry points, not arbitrary nested dependencies."""

    def exists(p: Path) -> bool:
        try:
            ensure_plain_path(p)
            return p.is_file()
        except (OSError, ValueError):
            return False

    meta = root / "pyproject.toml"
    data: dict[str, Any] = {}
    if exists(meta):
        try:
            data = tomllib.loads(meta.read_text(encoding="utf-8")).get("project", {})
        except (OSError, ValueError):
            pass
    scripts = data.get("scripts", {}) if isinstance(data, dict) else {}
    packages = (
        {str(v).split(".")[0].split(":")[0] for v in scripts.values()}
        if isinstance(scripts, dict)
        else set()
    )
    roots = [root, *(root / name for name in sorted(packages) if name.isidentifier())]
    found = {}
    if platform == "cli" or scripts:
        found["cli"] = "pyproject.toml" if scripts else "fundev.yaml"
    for package in roots:
        for candidate in (package / "web/api.py", package / "api.py", package / "backend/main.py"):
            if exists(candidate):
                found["api"] = candidate.relative_to(root).as_posix()
                break
        for directory in ("web/frontend", "frontend", "web"):
            candidate = package / directory / "package.json"
            if exists(candidate):
                found["web"] = candidate.relative_to(root).as_posix()
                break
    plugins = root / "plugins"
    try:
        ensure_plain_path(plugins)
        if plugins.is_dir() and any(
            exists(d / file)
            for d in plugins.iterdir()
            for file in ("package.json", ".claude-plugin/plugin.json", ".codex-plugin/plugin.json")
        ):
            found["plugins"] = "plugins"
    except (OSError, ValueError):
        pass
    return found


def component_paths(root: Path, prefix: str) -> list[Path]:
    directory = root / "output" / "quality-evidence" / prefix
    return [directory / "components.json", *(directory / f"{key}.xml" for key in COMPONENT_NAMES)]


def component_checks(root: Path, prefix: str, surfaces: dict[str, str]) -> list[QualityCheck]:
    if len(surfaces) < 2:
        return []
    paths = component_paths(root, prefix)
    manifest = paths[0]
    error = "尚未取得当前代码的分组件测试记录"
    payload: dict[str, Any] = {}
    try:
        for path in paths:
            ensure_plain_path(path)
        if manifest.is_file():
            raw = json.loads(manifest.read_text(encoding="utf-8"))
            suites = raw["suites"]
            if not isinstance(suites, dict) or set(suites) != set(surfaces):
                raise ValueError("组件范围不匹配")
            expected = build_evidence_identity(
                root, artifact_name="component-tests", dependencies=paths[1:]
            )
            matched, _ = evidence_identity_matches(raw, expected=expected)
            if (
                not matched
                or raw.get("target") != prefix
                or raw.get("passed") is not True
                or raw["evidence_identity"].get("artifact_name") != "component-tests"
                or raw["evidence_identity"].get("dependencies") != expected["dependencies"]
            ):
                raise ValueError("版本或输入不匹配")
            payload = suites
    except (ValueError, KeyError, OSError, TypeError, AttributeError):
        error = "组件清单、测试明细或版本绑定无效，请重新执行验证"
    results = []
    for key, source in surfaces.items():
        xml = manifest.with_name(f"{key}.xml")
        check = QualityCheck(
            name=COMPONENT_NAMES[key],
            category="component",
            description=f"验证 {source} 对应的实际行为",
            status=CheckStatus.BLOCKED,
            score=0,
            details=error,
            evidence=xml.relative_to(root).as_posix(),
        )
        if key in payload:
            try:
                cases = payload[key]
                if (
                    not isinstance(cases, list)
                    or not cases
                    or not all(isinstance(n, str) and n.strip() for n in cases)
                ):
                    raise ValueError("无用例")
                result = parse_junit_summary(xml, required_cases=tuple(cases))
                if (
                    result.executed != len(set(cases))
                    or result.errors
                    or result.failures
                    or result.skipped
                ):
                    raise ValueError("执行未通过")
                check.status = CheckStatus.PASSED
                check.score = 100
                check.details = f"{result.executed} 项通过，已核对输入与代码版本。"
            except (ValueError, OSError):
                check.details = "用例不全、未执行、失败或报告损坏"
                check.status = CheckStatus.FAILED
        results.append(check)
    return results
