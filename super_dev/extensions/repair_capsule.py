"""FAIL -> PASS 自愈修复经验胶囊（Repair Capsules）。

借鉴 DeepSeek Harness / LocalHarness 的自我修复抽取思路：
- 自动识别同一检查项的 ``FAIL -> PASS`` 序列并提炼可复用修复经验；
- 对用户绝对路径、API Token、AKIA/PAT 密钥与 Bearer 凭据做强制脱敏；
- 默认以 ``status="proposed"`` 写入 ``.super-dev/memory/proposals/``，必须经过人类或维护者批准才进入长期记忆，绝不静默污染执行基线。
"""

from __future__ import annotations

import hashlib
import json
import re
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from ..memory.store import MemoryEntry, MemoryStore

_REDACT_PATTERNS: tuple[tuple[re.Pattern[str], str], ...] = (
    (re.compile(r"[A-Za-z]:\\Users\\[^\\\s\"']+"), "<USER_HOME>"),
    (re.compile(r"/(?:Users|home)/[^/\s\"']+"), "<USER_HOME>"),
    (re.compile(r"\bAKIA[0-9A-Z]{16}\b"), "<REDACTED_AWS_KEY>"),
    (
        re.compile(r"\b(?:ghp_[A-Za-z0-9]{12,}|github_pat_[A-Za-z0-9_]{12,})\b"),
        "<REDACTED_GH_TOKEN>",
    ),
    (re.compile(r"\bsk-(?:proj-|live-|ant-)?[A-Za-z0-9]{12,}\b"), "<REDACTED_API_KEY>"),
    (re.compile(r"(Bearer\s+)[A-Za-z0-9._\-]+", re.IGNORECASE), r"\1<REDACTED_TOKEN>"),
    (re.compile(r"(https?://[^:/\s]+:)[^@\s]+@"), r"\1<REDACTED>@"),
)


def redact_sensitive_text(text: str) -> str:
    """对修复记录中的用户目录与潜在密钥/口令进行脱敏。"""
    cleaned = str(text or "")
    for pattern, replacement in _REDACT_PATTERNS:
        cleaned = pattern.sub(replacement, cleaned)
    return cleaned.strip()


@dataclass
class RepairCapsule:
    """一次可审核的 ``FAIL -> PASS`` 修复经验胶囊。"""

    check_name: str
    failed_summary: str
    passed_summary: str
    root_cause: str = ""
    fix_pattern: str = ""
    changed_files: list[str] = field(default_factory=list)
    fingerprint: str = ""
    created_at: str = ""

    def __post_init__(self) -> None:
        self.check_name = str(self.check_name or "check").strip()
        self.failed_summary = redact_sensitive_text(self.failed_summary)
        self.passed_summary = redact_sensitive_text(self.passed_summary)
        self.root_cause = redact_sensitive_text(self.root_cause or self.failed_summary)
        self.fix_pattern = redact_sensitive_text(self.fix_pattern)
        self.changed_files = [
            redact_sensitive_text(str(item).replace("\\", "/"))
            for item in self.changed_files
            if str(item).strip()
        ]
        if not self.created_at:
            self.created_at = datetime.now(timezone.utc).isoformat()
        if not self.fingerprint:
            raw = f"{self.check_name}|{self.failed_summary}|{self.fix_pattern}|{'|'.join(sorted(self.changed_files))}"
            self.fingerprint = hashlib.sha256(raw.encode("utf-8")).hexdigest()[:16]

    def to_dict(self) -> dict[str, Any]:
        return {
            "check_name": self.check_name,
            "failed_summary": self.failed_summary,
            "passed_summary": self.passed_summary,
            "root_cause": self.root_cause,
            "fix_pattern": self.fix_pattern,
            "changed_files": list(self.changed_files),
            "fingerprint": self.fingerprint,
            "created_at": self.created_at,
        }

    def to_memory_entry(self) -> MemoryEntry:
        slug = re.sub(r"[^a-z0-9]+", "-", self.check_name.lower()).strip("-") or "repair"
        lines = [
            f"### Check: {self.check_name}",
            f"- Fingerprint: `{self.fingerprint}`",
            f"- Failure Signal: {self.failed_summary}",
            f"- Pass Confirmation: {self.passed_summary}",
        ]
        if self.fix_pattern:
            lines.append(f"- Fix Pattern: {self.fix_pattern}")
        if self.changed_files:
            lines.append("- Changed Files:")
            for f in self.changed_files[:10]:
                lines.append(f"  - `{f}`")
        return MemoryEntry(
            name=f"repair-{slug}-{self.fingerprint[:8]}",
            description=f"FAIL->PASS repair capsule for {self.check_name}: {self.root_cause[:80]}",
            type="feedback",
            filename=f"repair_{slug}_{self.fingerprint[:8]}.md",
            content="\n".join(lines),
            status="proposed",
            kind="repair_capsule",
        )


def extract_repair_capsules(
    runs: list[dict[str, Any]],
    *,
    memory_store: MemoryStore | None = None,
) -> list[RepairCapsule]:
    """从检查运行序列中抽取 ``FAIL -> PASS`` 修复胶囊并可选提交为待审提案。"""
    latest_failure_by_check: dict[str, dict[str, Any]] = {}
    capsules: list[RepairCapsule] = []
    seen_fingerprints: set[str] = set()

    for run in runs:
        if not isinstance(run, dict):
            continue
        check_name = str(run.get("check_name") or run.get("name") or "").strip()
        if not check_name:
            continue
        raw_status = str(run.get("status", "")).strip().upper()
        key = check_name.lower()
        if raw_status in {"FAIL", "FAILED", "ERROR"}:
            latest_failure_by_check[key] = run
        elif raw_status in {"PASS", "PASSED", "OK"} and key in latest_failure_by_check:
            failure = latest_failure_by_check.pop(key)
            capsule = RepairCapsule(
                check_name=check_name,
                failed_summary=str(failure.get("summary") or failure.get("error") or "failed"),
                passed_summary=str(run.get("summary") or "passed"),
                root_cause=str(failure.get("root_cause") or failure.get("summary") or ""),
                fix_pattern=str(run.get("fix_pattern") or run.get("notes") or ""),
                changed_files=list(run.get("changed_files") or failure.get("changed_files") or []),
            )
            if capsule.fingerprint in seen_fingerprints:
                continue
            seen_fingerprints.add(capsule.fingerprint)
            capsules.append(capsule)
            if memory_store is not None:
                entry = capsule.to_memory_entry()
                existing_proposals = {p.filename for p in memory_store.list_proposals(status="all")}
                if entry.filename not in existing_proposals and not memory_store.find_duplicate(
                    entry.name, entry.type
                ):
                    memory_store.propose(entry)
    return capsules


class RepairTransitionTracker:
    """持久化检查运行轨迹（``.super-dev/repair-history.json``）以增量捕捉 FAIL->PASS。"""

    def __init__(self, project_dir: Path) -> None:
        self.project_dir = Path(project_dir).resolve()
        self.history_file = self.project_dir / ".super-dev" / "repair-history.json"

    def load_runs(self) -> list[dict[str, Any]]:
        if not self.history_file.is_file():
            return []
        try:
            payload = json.loads(self.history_file.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            return []
        if isinstance(payload, dict) and isinstance(payload.get("runs"), list):
            return [dict(item) for item in payload["runs"] if isinstance(item, dict)]
        return []

    def record_run(
        self,
        *,
        check_name: str,
        status: str,
        summary: str = "",
        changed_files: list[str] | None = None,
        fix_pattern: str = "",
        memory_store: MemoryStore | None = None,
    ) -> list[RepairCapsule]:
        runs = self.load_runs()
        runs.append(
            {
                "check_name": check_name,
                "status": status.upper(),
                "summary": redact_sensitive_text(summary),
                "changed_files": [str(f).replace("\\", "/") for f in (changed_files or [])],
                "fix_pattern": redact_sensitive_text(fix_pattern),
                "at": datetime.now(timezone.utc).isoformat(),
            }
        )
        runs = runs[-50:]
        self.history_file.parent.mkdir(parents=True, exist_ok=True)
        self.history_file.write_text(
            json.dumps({"runs": runs}, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
        )
        return extract_repair_capsules(runs, memory_store=memory_store)
