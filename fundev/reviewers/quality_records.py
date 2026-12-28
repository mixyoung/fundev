"""Bound, read-only quality history. A displayed record never grants approval."""

from __future__ import annotations

import json
import math
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

from ..atomic_io import atomic_write_text
from ..config import ConfigManager
from ..user_directories import ensure_plain_path
from .fresh_verification_evidence import stored_quality_evidence_dependencies
from .quality_scope import METHOD, quality_target


def _read_json(path: Path) -> dict[str, Any]:
    ensure_plain_path(path)
    if not path.is_file():
        return {}
    if path.stat().st_size > 8 * 1024 * 1024:
        raise ValueError("报告超过可显示大小")
    data = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(data, dict):
        raise ValueError("报告格式不正确")
    return data


def _number(value: Any) -> float:
    if type(value) not in (int, float) or not math.isfinite(value) or not 0 <= value <= 100:
        raise ValueError("报告分值不正确")
    return float(value)


def quality_report_problem(data: dict[str, Any]) -> str:
    """One decision for the dashboard, release checks and proof package."""
    from .quality_gate import QualityGateChecker
    from .quality_gate_models import CheckStatus, QualityCheck

    try:
        passed = data["passed"]
        if type(passed) is not bool:
            return "通过标记不是布尔值"
        status = data.get("status", "PASS" if passed else "FAIL")
        if status not in {"PASS", "FAIL", "BLOCKED"} or (status == "PASS") != passed:
            return "通过标记和报告状态不一致"
        identity = data["evidence_identity"]
        if identity.get("artifact_name") != "quality-gate":
            return "不是质量报告"
        envelope = data.get("evidence_envelope")
        if envelope is not None:
            if (
                envelope.get("status") != status
                or envelope.get("evidence_type") != "quality-gate"
                or envelope.get("work_item_id") != identity.get("work_item_id")
                or envelope.get("candidate_digest") != identity.get("candidate_digest")
                or envelope.get("subject", {}).get("digest") != identity.get("candidate_digest")
            ):
                return "证据封套与质量报告不一致"
        if passed and data.get("critical_failures"):
            return "仍有关键失败项"
        if "method" not in data and "checks" not in data and "gate_score" not in data:
            # Compatibility for early identity-bound JSON without a breakdown.
            if (
                passed
                and "threshold" in data
                and _number(data.get("weighted_score", data.get("total_score", data.get("score"))))
                < _number(data["threshold"])
            ):
                return "得分低于阈值"
            return ""
        if data["method"] != METHOD or not envelope or data["status"] != status:
            return "质量报告缺少有效的状态或证据封套"
        if not isinstance(data["critical_failures"], list) or not isinstance(data["checks"], list):
            return "缺少检查明细"
        weighted = weight = 0.0
        required_failed = required_blocked = False
        for entry in data["checks"]:
            check = QualityCheck(
                entry["name"],
                entry["category"],
                entry["description"],
                CheckStatus(entry["status"]),
                entry["score"],
                _number(entry["weight"]),
            )
            score = _number(check.score)
            if entry["scored"] is not check.scored:
                return "计分范围与检查状态不一致"
            if check.scored:
                weight += check.weight
                weighted += score * check.weight
            required = QualityGateChecker.CHECKS_CONFIG.get(check.category, {}).get("required")
            if required or check.category in {"external_review", "validation_rules"}:
                required_failed |= check.status == CheckStatus.FAILED
            if required:
                required_blocked |= check.status == CheckStatus.BLOCKED
        actual = weighted / weight if weight else 0.0
        if any(abs(_number(data[k]) - actual) > 1e-6 for k in ("gate_score", "weighted_score")):
            return "检查明细与加权分不一致"
        threshold = _number(data["threshold"])
        if passed and (not weight or actual < threshold or required_failed or required_blocked):
            return "分数或必检项不符合通过条件"
    except (KeyError, TypeError, AttributeError, ValueError, OverflowError):
        return "质量报告字段不完整或类型不正确"
    return ""


def _summary(data: dict[str, Any]) -> dict[str, Any]:
    context = data["summary"]["summary_context"]
    status = data["status"]
    if status not in {"PASS", "FAIL", "BLOCKED"} or (status == "PASS") is not data["passed"]:
        raise ValueError("报告状态不一致")
    return {
        "project": context["project_name"],
        "work_item": context["work_item_id"],
        "method": data["method"],
        "at": data["measured_at"],
        "status": status,
        "score": _number(data["gate_score"]),
        "threshold": _number(data["threshold"]),
        "candidate": data["evidence_identity"]["candidate_digest"],
    }


def save_quality_record(root: Path, path: Path, payload: dict[str, Any]) -> None:
    """Store only aggregate data in the bounded history, never raw diagnostics."""
    ensure_plain_path(path)
    payload["measured_at"] = datetime.now(UTC).isoformat()
    if payload.get("method") == METHOD:
        context = payload["summary"]["summary_context"]
        if "project_name" not in context or "work_item_id" not in context:
            config = ConfigManager(root).load()
            name = str(config.name or root.name) if (root / "fundev.yaml").exists() else root.name
            prefix, item, valid, _ = quality_target(root, name)
            if not valid or path.name != f"{prefix}-quality-gate.json":
                raise ValueError("缺少可核对的项目范围，拒绝写入其他项目的报告")
            context.setdefault("project_name", " ".join(name.split()))
            context.setdefault("work_item_id", item)
        row = _summary(payload)
        history = path.with_suffix(".history.json")
        previous = _read_json(history)
        rows = previous.get("measurements", [])
        if not isinstance(rows, list):
            raise ValueError("历史记录损坏，保留原文件")
        atomic_write_text(
            history, json.dumps({"measurements": [*rows[-29:], row]}, ensure_ascii=False, indent=2)
        )
    atomic_write_text(path, json.dumps(payload, ensure_ascii=False, indent=2))


def read_quality_record(root: Path) -> dict[str, Any]:
    """The API reads a single target. Never follow filenames from request parameters."""
    root = root.resolve()
    name = str(ConfigManager(root).load().name or root.name)
    if name == "my-project" and not (root / "fundev.yaml").is_file():
        name = root.name
    prefix, item, valid, _ = quality_target(root, name)
    if not valid:
        return {"state": "invalid", "message": "当前工作项绑定无效，请先核对项目与任务。"}
    path = root / "output" / f"{prefix}-quality-gate.json"
    try:
        data = _read_json(path)
        if not data:
            return {
                "state": "missing",
                "message": "当前项目还没有质量报告。请在项目根目录运行 fundev quality。",
            }
        if data.get("method") != METHOD:
            return {
                "state": "legacy",
                "message": "旧报告不含当前评分依据，请重新运行 fundev quality。",
            }
        row = _summary(data)
        if row["work_item"] != item or row["project"] != " ".join(name.split()):
            raise ValueError("项目或工作项不匹配")
        if problem := quality_report_problem(data):
            raise ValueError(problem)
        checks = data["checks"]
        _, binding = stored_quality_evidence_dependencies(root, data)
        history = _read_json(path.with_suffix(".history.json")).get("measurements", [])
        rows = []
        for old in history[-30:]:
            if isinstance(old, dict) and all(
                old.get(k) == row[k] for k in ("project", "work_item", "method")
            ):
                rows.append(
                    {
                        "at": str(old["at"]),
                        "score": _number(old["score"]),
                        "threshold": _number(old["threshold"]),
                        "status": str(old["status"]),
                    }
                )
        return {
            **row,
            "state": "current" if binding == "matched" else "stale",
            "file": path.relative_to(root).as_posix(),
            "history": rows,
            "surfaces": data.get("surfaces", {}),
            "checks": checks,
            "critical_failures": data["critical_failures"],
        }
    except (AttributeError, KeyError, TypeError, OSError, ValueError, OverflowError):
        return {
            "state": "invalid",
            "message": "无法核对报告身份或完整性。请检查项目并重新运行 fundev quality。",
        }
