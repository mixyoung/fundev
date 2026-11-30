"""Explicit development verification; ordinary Hook input never reaches this runner.

The existing pytest plan, execution sandbox and result parser are reused. Results
stay outside the delivery extension history. Coverage is deliberately conservative:
a directly executed, unfiltered test-file target can settle that test file; source
files without an existing reviewed mapping remain pending, regardless of imports,
file-name similarity or a successful directory-wide test command.
"""

from __future__ import annotations

import hashlib
import importlib.util
import json
import re
import sys
import uuid
from collections.abc import Callable
from dataclasses import dataclass, field
from pathlib import Path
from threading import Event
from typing import Any

from defusedxml import ElementTree

from ..artifact_utils import resolve_work_item_identity
from ..atomic_io import atomic_write_text
from ..config import ConfigManager
from ..extensions.evidence import build_candidate_identity, utc_now
from ..extensions.manifest import load_manifest
from ..extensions.models import ExtensionStatus, PytestSummary, PytestVerificationPlan, WriteSpec
from ..extensions.path_guard import PathGuard
from ..extensions.pytest_plan import parse_pytest_verification_plan
from ..extensions.service import ExtensionService, PytestPlanRun
from ..review_state import load_workflow_state
from ..specs import ChangeManager, SpecValidator
from ..state_store import StateStore
from ..workflow_guard import (
    WorkflowGateError,
    require_bound_work_item,
    require_docs_confirmation,
    require_preview_confirmation,
)
from .edit_debt import EditDebtTracker

_DEVELOPMENT_STAGES = frozenset({"frontend", "backend"})
_COVERAGE_OPTIONS = frozenset({"-q", "-v", "-vv", "-s", "--disable-warnings"})
_WRITES = WriteSpec(
    allowed=(".super-dev/edit-debt.json", "output/edit-debt-verification/**"),
    forbidden=("$USER_SURFACES/**",),
)


def _digest(payload: bytes) -> str:
    return "sha256:" + hashlib.sha256(payload).hexdigest()


def _optional_bytes(path: Path) -> bytes | None:
    try:
        return path.read_bytes()
    except FileNotFoundError:
        return None


@dataclass
class DebtVerificationOutcome:
    status: ExtensionStatus = ExtensionStatus.BLOCKED
    message: str = "本次未启动"
    test_status: ExtensionStatus | None = None
    application_status: str = "not_applied"
    run_id: str = ""
    report: str = ""
    plan: dict[str, Any] | None = None
    summary: dict[str, Any] | None = None
    cleared_files: list[str] | None = field(default_factory=list)
    pending_files: list[str] | None = None

    def to_dict(self) -> dict[str, Any]:
        return {
            "status": self.status.value,
            "test_status": self.test_status.value if self.test_status else "NOT_RUN",
            "application_status": self.application_status,
            "message": self.message,
            "run_id": self.run_id,
            "report": self.report,
            "plan": self.plan,
            "summary": self.summary,
            "cleared_files": self.cleared_files,
            "pending_files": self.pending_files,
            "formal_evidence": False,
        }


class DebtVerificationService:
    """Core-only entry for an explicitly requested, configured development test."""

    def __init__(self, project_dir: Path):
        self.project_dir = Path(project_dir).resolve()
        self.tracker = EditDebtTracker(self.project_dir)
        self.service = ExtensionService(self.project_dir)
        self.path_guard = PathGuard(
            self.project_dir, _WRITES, user_directories=self.service.user_directories
        )

    def _guard_path(self, path: Path) -> None:
        decision = self.path_guard.check_write(path)
        if not decision.allowed:
            raise ValueError(decision.reason)

    def _context(self) -> dict[str, Any]:
        docs = require_docs_confirmation(
            self.project_dir, action="verify_edit_debt", requested_phases=["backend"]
        )
        if docs.get("confirmed") is not True:
            raise ValueError("没有当前版本的实际文档确认")
        identity = resolve_work_item_identity(self.project_dir)
        if identity.legacy or not identity.valid or identity.binding_status != "bound":
            raise ValueError("限定验证需要当前正式绑定的工作项")
        require_bound_work_item(
            self.project_dir, identity.active_change_id, action="verify_edit_debt"
        )
        state = load_workflow_state(self.project_dir) or {}
        stage = str(state.get("status", "")).strip()
        if stage not in _DEVELOPMENT_STAGES:
            raise ValueError(f"当前阶段不允许开发期限定验证：{stage or '未知'}")
        preview = require_preview_confirmation(
            self.project_dir, action="verify_edit_debt", requested_phases=[stage]
        )
        change = ChangeManager(self.project_dir).load_change(identity.active_change_id)
        if change is None or not change.tasks or not change.spec_deltas:
            raise ValueError("当前工作项缺少有效规格或任务")
        if not SpecValidator(self.project_dir).validate_change(identity.active_change_id).is_valid:
            raise ValueError("当前工作项规格校验未通过")
        change_dir = self.project_dir / ".super-dev" / "changes" / identity.active_change_id
        spec_paths = [change_dir / name for name in ("change.yaml", "tasks.md")]
        spec_paths.extend(sorted((change_dir / "specs").rglob("*.md")))
        fingerprints: dict[str, str | None] = {}
        for name in ("plan.md", "proposal.md", "checklist.md", "design.md", "adoption.md"):
            path = change_dir / name
            if not path.resolve().is_relative_to(self.project_dir):
                raise ValueError("规格文件不在当前项目内")
            content = _optional_bytes(path)
            fingerprints[name] = _digest(content) if content is not None else None
        for path in spec_paths:
            if not path.resolve().is_relative_to(self.project_dir):
                raise ValueError("规格文件不在当前项目内")
            fingerprints[path.relative_to(change_dir).as_posix()] = _digest(path.read_bytes())
        return {
            "work_item_id": identity.work_item_id,
            "active_change_id": identity.active_change_id,
            "stage": stage,
            "revision": state.get("revision"),
            "docs_digest": docs["artifact_binding"]["digest"],
            "preview_required": preview["required"],
            "preview_digest": preview.get("confirmed_artifact_binding", {}).get("digest", ""),
            "spec_files": fingerprints,
        }

    def _plan(self) -> PytestVerificationPlan:
        # Do not reuse a process-wide cached configuration after a normal edit.
        config = ConfigManager(self.project_dir).load().extensions
        if not isinstance(config, dict) or config.get("enabled") is not True:
            raise ValueError("当前项目未启用受限验证计划")
        allowed = config.get("allowed_builtin_methods", [])
        if not isinstance(allowed, list) or self.service.FRESH_VERIFICATION_ID not in allowed:
            raise ValueError("当前项目未允许该受限测试内核")
        return parse_pytest_verification_plan(config.get("fresh_verification"))

    def _config_bytes(self) -> dict[str, bytes | None]:
        return {
            name: _optional_bytes(self.project_dir / name)
            for name in (
                "super-dev.yaml",
                "super-dev.yml",
                "pyproject.toml",
                "pytest.ini",
                ".pytest.ini",
                "pytest.toml",
                ".pytest.toml",
                "setup.cfg",
                "tox.ini",
            )
        }

    def _pending_versions(self, files: list[str]) -> dict[str, str | None]:
        versions: dict[str, str | None] = {}
        for name in files:
            if Path(name).suffix == ".py":
                content = _optional_bytes(self.project_dir / name)
                versions[name] = _digest(content) if content is not None else None
        return versions

    def _covered_files(self, run: PytestPlanRun, manifest: Any) -> tuple[set[str], dict[Path, str]]:
        """Attribute only complete, unambiguous direct test-file batches."""
        covered: set[str] = set()
        reports: dict[Path, str] = {}
        for batch in run.batches:
            parsed = self.service._call_builtin(
                manifest,
                {
                    "run_id": "development-batch",
                    "junit_path": batch.junit_path,
                    "execution": batch.execution,
                },
            )
            summary = parsed.get("summary")
            if not isinstance(summary, PytestSummary):
                raise ValueError("缺少本次完整的分批测试报告")
            reports[batch.junit_path] = summary.junit_digest
            if (
                parsed.get("status") != ExtensionStatus.PASS
                or summary.skipped
                or not batch.execution.process_tree_clean
            ):
                continue
            targets: list[str] = []
            supported = True
            for arg in batch.args:
                if arg in _COVERAGE_OPTIONS or arg.startswith(("--tb=", "--color=")):
                    continue
                if arg.startswith("-") or "::" in arg:
                    supported = False
                    break
                targets.append(arg)
            if not supported or len(targets) != 1:
                continue
            target = self.project_dir / targets[0]
            relative = self.tracker.normalize_rel_path(targets[0])
            if not relative or not target.is_file() or target.suffix != ".py":
                continue
            # The plan's spelling and the aggregate count are not coverage.
            # Require actual cases attributed by this batch's own JUnit report.
            raw = batch.junit_path.read_bytes()
            if _digest(raw) != summary.junit_digest:
                raise ValueError("分批报告在读取期间发生变化")
            root = ElementTree.fromstring(
                raw, forbid_dtd=True, forbid_entities=True, forbid_external=True
            )
            cases = [
                element for element in root.iter() if element.tag.rsplit("}", 1)[-1] == "testcase"
            ]
            module = relative.removesuffix(".py").replace("/", ".")
            if len(cases) != summary.tests or not cases:
                continue
            if any(
                not (
                    case.get("classname", "") == module
                    or case.get("classname", "").startswith(module + ".")
                )
                for case in cases
            ):
                continue
            # A selected subset cannot settle an entire edited test file.
            if re.search(r"\b[1-9]\d* deselected\b", batch.execution.stdout):
                continue
            config_bytes = self._config_bytes()
            if any(
                re.search(rb"(?m)^\s*addopts\s*=", content)
                for name, content in config_bytes.items()
                if name != "super-dev.yaml" and content
            ):
                continue
            # Console summaries (especially -qq) are not collection evidence.
            # Require this batch's structured before/after selection observation.
            if batch.collection_path is None:
                continue
            self._guard_path(batch.collection_path)
            collection_bytes = batch.collection_path.read_bytes()
            collection = json.loads(collection_bytes)
            if not isinstance(collection, dict):
                raise ValueError("本次测试收集记录无效")
            reports[batch.collection_path] = _digest(collection_bytes)
            collected, selected = collection.get("collected"), collection.get("selected")
            if (
                collection.get("schema_version") != 1
                or collection.get("receipt_id") != batch.collection_id
                or collection.get("collection_complete") is not True
                or collection.get("exit_code") != 0
                or collection.get("deselected") != 0
                or not isinstance(collected, list)
                or not isinstance(selected, list)
                or not all(isinstance(item, str) for item in collected + selected)
                or len(collected) != len(set(collected))
                or sorted(collected) != sorted(selected)
                or len(selected) != summary.tests
                or any(item.split("::", 1)[0] != relative for item in selected)
            ):
                continue
            covered.add(relative)
        return covered, reports

    def run(
        self,
        *,
        cancel_event: Event | None = None,
        on_started: Callable[[PytestVerificationPlan], None] | None = None,
    ) -> DebtVerificationOutcome:
        outcome = DebtVerificationOutcome()
        try:
            return self._run(outcome, cancel_event=cancel_event, on_started=on_started)
        except (WorkflowGateError, OSError, RuntimeError, ValueError) as exc:
            outcome.status = (
                ExtensionStatus.FAIL
                if outcome.test_status == ExtensionStatus.FAIL
                else ExtensionStatus.BLOCKED
            )
            outcome.message = str(exc)
            return outcome
        finally:
            # Report a fresh read snapshot, not the pre-run list after later edits.
            # An uncertain write outcome must remain explicitly unknown.
            if outcome.application_status != "unknown":
                try:
                    self._guard_path(self.tracker.debt_file)
                    current = self.tracker.load()
                    outcome.pending_files = (
                        None if current.integrity_error else list(current.pending_files)
                    )
                except (OSError, RuntimeError, ValueError):
                    outcome.pending_files = None

    def _run(
        self,
        outcome: DebtVerificationOutcome,
        *,
        cancel_event: Event | None,
        on_started: Callable[[PytestVerificationPlan], None] | None,
    ) -> DebtVerificationOutcome:
        if cancel_event is not None and cancel_event.is_set():
            raise ValueError("操作已取消，本次未启动")
        from ..user_directories import ensure_plain_path

        self._guard_path(self.tracker.debt_file)
        ensure_plain_path(self.project_dir / ".super-dev/extensions/command-captures")
        with StateStore(self.project_dir).exclusive_commit():
            context = self._context()
            plan = self._plan()
            configuration = self._config_bytes()
            candidate = build_candidate_identity(self.project_dir)
            if candidate.head_sha and Path(candidate.repository).resolve() != self.project_dir:
                raise ValueError("代码身份对应父级 Git 仓库，无法可靠核对当前子项目；本次未启动")
            state = self.tracker.load()
            if state.integrity_error:
                raise ValueError(state.integrity_error)
            original = _optional_bytes(self.tracker.debt_file)
            pending_before = list(state.pending_files)
            pending_versions = self._pending_versions(pending_before)
        outcome.pending_files = pending_before
        outcome.plan = plan.to_dict()
        manifest = load_manifest(self.service.fresh_verification_manifest_path)
        source = self.service.verify_source(manifest)
        if not source.passed:
            raise ValueError("受限测试内核来源核对未通过")
        pytest_spec = importlib.util.find_spec("pytest")
        if pytest_spec is None or pytest_spec.origin is None:
            raise ValueError("当前 Python 环境没有可用的 pytest")
        pytest_origin = Path(pytest_spec.origin).resolve()
        pytest_identity = _digest(pytest_origin.read_bytes())
        outcome.run_id = uuid.uuid4().hex
        run_dir = self.project_dir / "output" / "edit-debt-verification" / outcome.run_id
        if run_dir.exists():
            raise ValueError("本次运行目录已存在，不能复用旧结果")
        report_file = run_dir / "execution.json"
        for path in (report_file, run_dir / "pytest-temp", run_dir / "user-home", run_dir / "temp"):
            self._guard_path(path)
        run = self.service._run_pytest_plan(
            plan=plan,
            run_dir=run_dir,
            pytest_package_root=pytest_origin.parent.parent,
            cancel_event=cancel_event,
            on_started=(lambda: on_started(plan)) if on_started else None,
            collect_receipts=True,
        )
        if run.report_error:
            evaluated = {
                "status": (
                    ExtensionStatus.FAIL
                    if run.execution.status == ExtensionStatus.FAIL
                    else ExtensionStatus.BLOCKED
                ),
                "blocking_findings": [run.report_error],
            }
        else:
            evaluated = self.service._call_builtin(
                manifest,
                {
                    "run_id": outcome.run_id,
                    "junit_path": run.junit_path,
                    "execution": run.execution,
                },
            )
        test_status = evaluated.get("status")
        if not isinstance(test_status, ExtensionStatus):
            raise ValueError("本次测试结果类型无效")
        outcome.test_status = test_status
        summary = evaluated.get("summary")
        if isinstance(summary, PytestSummary):
            outcome.summary = {
                "tests": summary.tests,
                "executed": summary.executed,
                "skipped": summary.skipped,
                "failures": summary.failures,
                "errors": summary.errors,
                "junit_digest": summary.junit_digest,
            }
        covered: set[str] = set()
        report_digests: dict[Path, str] = {}
        blocking_findings = list(evaluated.get("blocking_findings", []))
        coverage_error = ""
        if test_status == ExtensionStatus.PASS:
            try:
                covered, report_digests = self._covered_files(run, manifest)
            except (OSError, ValueError) as exc:
                coverage_error = f"测试已执行，但覆盖证据不完整，待验证项未清除：{exc}"
                blocking_findings.append(coverage_error)
        report = {
            "schema_version": 1,
            "record_type": "development-edit-debt-verification",
            "formal_evidence": False,
            "run_id": outcome.run_id,
            "context": context,
            "candidate_digest": candidate.candidate_digest,
            "plan": plan.to_dict(),
            "python_version": sys.version.split()[0],
            "pytest_identity": pytest_identity,
            "source_digest": source.identity_digest,
            "test_status": test_status.value,
            "summary": outcome.summary,
            "blocking_findings": blocking_findings,
            "covered_test_files": sorted(covered),
            "pending_file_versions": pending_versions,
            "application_record": ".super-dev/edit-debt.json",
            "application_note": "执行证据本身不声明已清除；实际提交记录保存在原账本的同一运行编号中。",
            "batches": [
                {
                    "args": list(batch.args),
                    "exit_code": batch.execution.exit_code,
                    "status": batch.execution.status.value,
                    "process_tree_clean": batch.execution.process_tree_clean,
                    "junit": batch.junit_path.relative_to(run_dir).as_posix(),
                    "collection": (
                        batch.collection_path.relative_to(run_dir).as_posix()
                        if batch.collection_path is not None
                        else ""
                    ),
                    "stdout": batch.execution.stdout,
                    "stderr": batch.execution.stderr,
                }
                for batch in run.batches
            ],
        }
        report_text = json.dumps(report, ensure_ascii=False, indent=2) + "\n"
        self._guard_path(report_file)
        atomic_write_text(report_file, report_text)
        outcome.report = report_file.relative_to(self.project_dir).as_posix()
        if test_status != ExtensionStatus.PASS or coverage_error:
            outcome.status = ExtensionStatus.BLOCKED if coverage_error else test_status
            outcome.message = "；".join(blocking_findings) or "测试未通过，待验证项未清除"
            return outcome

        with StateStore(self.project_dir).exclusive_commit():
            self._guard_path(self.tracker.debt_file)
            self._guard_path(report_file)
            if cancel_event is not None and cancel_event.is_set():
                raise ValueError("应用结果前已取消，待验证项未清除")
            if self._context() != context:
                raise ValueError("工作项、阶段、确认或规格已变化，未清除当前记录")
            if self._plan() != plan or self._config_bytes() != configuration:
                raise ValueError("测试计划或配置已变化，未清除当前记录")
            if (
                build_candidate_identity(self.project_dir).candidate_digest
                != candidate.candidate_digest
                or self._pending_versions(pending_before) != pending_versions
            ):
                raise ValueError("测试期间代码版本发生变化，未清除当前记录")
            if _optional_bytes(self.tracker.debt_file) != original:
                current = self.tracker.load()
                outcome.pending_files = (
                    None if current.integrity_error else list(current.pending_files)
                )
                raise ValueError("待验证账本已有后写或变化，保留当前记录")
            if report_file.read_bytes() != report_text.encode("utf-8") or any(
                _digest(path.read_bytes()) != digest for path, digest in report_digests.items()
            ):
                raise ValueError("本次执行证据已变化，未清除当前记录")
            current_source = self.service.verify_source(manifest)
            if (
                _digest(pytest_origin.read_bytes()) != pytest_identity
                or not current_source.passed
                or current_source.identity_digest != source.identity_digest
            ):
                raise ValueError("测试工具身份已变化，未清除当前记录")
            cleared = sorted(covered.intersection(pending_before))
            if not cleared:
                outcome.status = ExtensionStatus.BLOCKED if pending_before else ExtensionStatus.PASS
                outcome.application_status = "no_coverage" if pending_before else "not_needed"
                outcome.message = (
                    "限定测试通过，但没有可直接归属的待验证项；生产文件或有歧义的目标继续保留。"
                    if pending_before
                    else "限定测试通过，当前无待验证项；不代表整项目或质量门通过。"
                )
                return outcome
            state.pending_files = [path for path in pending_before if path not in cleared]
            if not state.pending_files:
                state.edits_since_verify = 0
            state.last_verified_at = utc_now()
            state.last_verify_command = f"pytest plan:{plan.plan_id}"[:240]
            state.last_verification = {
                "kind": "development",
                "run_id": outcome.run_id,
                "work_item_id": context["work_item_id"],
                "candidate_digest": candidate.candidate_digest,
                "plan_id": plan.plan_id,
                "files": cleared,
                "full_project": False,
                "report": outcome.report,
                "report_digest": _digest(report_text.encode("utf-8")),
            }
            state.recent_history.append(
                {
                    "action": "development_verify",
                    "run_id": outcome.run_id,
                    "files": cleared,
                    "at": state.last_verified_at,
                }
            )
            # Preserve unrelated fields in a valid existing ledger, and commit once.
            payload = json.loads(original) if original is not None else {}
            payload.update(state.to_dict())
            target = json.dumps(payload, ensure_ascii=False, indent=2) + "\n"
            try:
                atomic_write_text(self.tracker.debt_file, target)
            except Exception:
                # A write may have committed before reporting an error. If the
                # subsequent read also fails, keep the outcome explicitly unknown.
                outcome.application_status = "unknown"
                outcome.cleared_files = None
                outcome.pending_files = None
                actual = _optional_bytes(self.tracker.debt_file)
                if actual == original:
                    outcome.application_status = "not_applied"
                    outcome.cleared_files = []
                    outcome.pending_files = pending_before
                    raise
                if actual != target.encode("utf-8"):
                    raise
                # Confirmed replacement: never roll back another writer or
                # report that no clearing happened after a successful commit.
            outcome.status = ExtensionStatus.PASS
            outcome.application_status = "applied"
            outcome.cleared_files = cleared
            outcome.pending_files = list(state.pending_files)
            outcome.message = f"限定验证通过：本次清除 {len(cleared)} 项；当前待验证项以返回清单为准，不代表质量门通过。"
            return outcome
