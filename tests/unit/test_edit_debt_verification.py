"""Development verification: real subprocesses in synthetic, owned projects.

Fixture confirmations represent test data only, never real operator authority.
No historical bypass payload, external report import or live model is exercised.
"""

from __future__ import annotations

import json
import subprocess
from pathlib import Path
from threading import Event, Timer

import pytest
import yaml

from super_dev.creators.spec_builder import SpecBuilder
from super_dev.enforcement import debt_verification as module
from super_dev.enforcement.debt_verification import DebtVerificationService
from super_dev.enforcement.edit_debt import EditDebtTracker
from super_dev.extensions.models import ExtensionStatus
from super_dev.review_state import load_workflow_state, save_workflow_state
from super_dev.specs import SpecValidator
from super_dev.work_item_identity import start_standard_work_item
from super_dev.workflow_guard import save_bound_docs_confirmation


@pytest.fixture(autouse=True)
def _isolate_git_discovery(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("GIT_CEILING_DIRECTORIES", str(tmp_path.parent))


def _git_project(root: Path) -> None:
    root.mkdir(parents=True, exist_ok=True)
    for args in (
        ["init", "--quiet"],
        [
            "-c",
            "user.name=Test Fixture",
            "-c",
            "user.email=test@example.invalid",
            "-c",
            "commit.gpgsign=false",
            "commit",
            "--quiet",
            "--allow-empty",
            "-m",
            "Synthetic fixture",
        ],
    ):
        subprocess.run(["git", *args], cwd=root, check=True, capture_output=True, timeout=15)


def _project(
    root: Path,
    *,
    args: list[str] | None = None,
    pending: tuple[str, ...] = ("test_first.py", "test_second.py"),
    isolate: bool = False,
    timeout: int = 30,
) -> EditDebtTracker:
    root.mkdir(parents=True, exist_ok=True)
    (root / "super-dev.yaml").write_text(
        yaml.safe_dump(
            {
                "name": "debt-check",
                "platform": "cli",
                "frontend": "none",
                "backend": "python",
                "extensions": {
                    "enabled": True,
                    "allowed_builtin_methods": ["fresh-verification"],
                    "fresh_verification": {
                        "profile": "pytest-current-python",
                        "plan_id": "development-check",
                        "args": args if args is not None else ["-q", "test_first.py"],
                        "timeout_seconds": timeout,
                        "isolate_targets": isolate,
                    },
                },
            },
            sort_keys=False,
        ),
        encoding="utf-8",
    )
    for name in ("first", "second"):
        (root / f"test_{name}.py").write_text(
            f"def test_{name}():\n    assert 2 + 2 == 4\n", encoding="utf-8"
        )
    (root / "source.py").write_text("VALUE = 1\n", encoding="utf-8")
    # Do not discover this repository's pytest configuration above the fixture.
    (root / "pytest.ini").write_text("[pytest]\n", encoding="utf-8")
    start_standard_work_item(root, "debt-check")
    output = root / "output"
    output.mkdir(exist_ok=True)
    for kind in ("research", "prd", "architecture", "uiux"):
        (output / f"debt-check-{kind}.md").write_text(
            f"# {kind}\nSynthetic CLI fixture; explicit development testing only.\n",
            encoding="utf-8",
        )
    save_bound_docs_confirmation(
        root, {"status": "confirmed", "actor": "user", "comment": "Synthetic fixture only"}
    )
    SpecBuilder(root, "debt-check", "Verify the fixed test plan").create_change(
        [
            {
                "spec_name": "core",
                "req_name": "fixed-test-plan",
                "description": "Execute the configured test and keep unrelated pending files.",
                "scenarios": [
                    {
                        "given": "two pending files",
                        "when": "one file is tested",
                        "then": "only that file is settled",
                    }
                ],
            }
        ],
        {"frontend": "none", "backend": "python"},
        scenario="1-N+1",
        changed_surfaces={"backend"},
    )
    (root / ".super-dev/changes/debt-check/plan.md").write_text(
        "# Plan\n## Context\nExercise only this synthetic CLI fixture and its fixed test plan.\n",
        encoding="utf-8",
    )
    result = SpecValidator(root).validate_change("debt-check")
    assert result.is_valid, result.errors
    _stage(root, "backend")
    tracker = EditDebtTracker(root)
    for name in pending:
        tracker.record_edit(name)
    return tracker


def _stage(root: Path, stage: str) -> None:
    state = load_workflow_state(root)
    assert state is not None
    save_workflow_state(root, {**state, "status": stage}, expected_revision=state["revision"])


def _config(root: Path, **plan_values: object) -> None:
    path = root / "super-dev.yaml"
    data = yaml.safe_load(path.read_text(encoding="utf-8"))
    data["extensions"]["fresh_verification"].update(plan_values)
    path.write_text(yaml.safe_dump(data, sort_keys=False), encoding="utf-8")


def test_real_run_clears_only_directly_covered_file(tmp_path: Path) -> None:
    tracker = _project(tmp_path)
    before = tracker.load()
    workflow = (tmp_path / ".super-dev/workflow-state.json").read_bytes()
    outcome = DebtVerificationService(tmp_path).run()
    assert outcome.status == ExtensionStatus.PASS, outcome.to_dict()
    assert outcome.test_status == ExtensionStatus.PASS
    assert outcome.cleared_files == ["test_first.py"]
    assert outcome.pending_files == ["test_second.py"]
    current = tracker.load()
    assert current.pending_files == ["test_second.py"]
    assert current.total_edits == before.total_edits
    assert current.edits_since_verify == before.edits_since_verify
    assert current.last_verification["full_project"] is False
    assert current.last_verification["run_id"] == outcome.run_id
    assert current.last_verification["kind"] == "development"
    assert (tmp_path / ".super-dev/workflow-state.json").read_bytes() == workflow
    assert not (tmp_path / ".super-dev/extensions/history.jsonl").exists()
    report = json.loads((tmp_path / outcome.report).read_text(encoding="utf-8"))
    assert report["formal_evidence"] is False
    assert report["summary"]["executed"] == 1
    assert report["covered_test_files"] == ["test_first.py"]
    assert report["batches"][0]["exit_code"] == 0
    assert report["batches"][0]["process_tree_clean"]


@pytest.mark.parametrize("isolate", [False, True])
def test_multiple_targets_require_unambiguous_batches(tmp_path: Path, isolate: bool) -> None:
    tracker = _project(tmp_path, args=["-q", "test_first.py", "test_second.py"], isolate=isolate)
    before = tracker.debt_file.read_bytes()
    outcome = DebtVerificationService(tmp_path).run()
    assert outcome.test_status == ExtensionStatus.PASS, outcome.to_dict()
    if isolate:
        assert outcome.cleared_files == ["test_first.py", "test_second.py"]
        assert not tracker.load().pending_files
        assert tracker.load().edits_since_verify == 0
    else:
        assert outcome.application_status == "no_coverage"
        assert tracker.debt_file.read_bytes() == before


@pytest.mark.parametrize("args", [["-q", "."], ["-q", "test_first.py"]])
def test_passing_tests_do_not_infer_production_file_coverage(
    tmp_path: Path, args: list[str]
) -> None:
    tracker = _project(tmp_path, args=args, pending=("source.py",))
    before = tracker.debt_file.read_bytes()
    outcome = DebtVerificationService(tmp_path).run()
    assert outcome.test_status == ExtensionStatus.PASS, outcome.to_dict()
    assert outcome.status == ExtensionStatus.BLOCKED
    assert outcome.application_status == "no_coverage"
    assert outcome.cleared_files == []
    assert tracker.debt_file.read_bytes() == before


@pytest.mark.parametrize(
    ("body", "status"),
    [
        ("def test_failed():\n    assert False\n", ExtensionStatus.FAIL),
        ("VALUE = 1\n", ExtensionStatus.BLOCKED),
        (
            "import pytest\n@pytest.mark.skip(reason='ordinary unavailable fixture')\ndef test_skipped():\n    assert True\n",
            ExtensionStatus.BLOCKED,
        ),
    ],
)
def test_real_nonpassing_results_never_clear(
    tmp_path: Path, body: str, status: ExtensionStatus
) -> None:
    tracker = _project(tmp_path)
    (tmp_path / "test_first.py").write_text(body, encoding="utf-8")
    before = tracker.debt_file.read_bytes()
    outcome = DebtVerificationService(tmp_path).run()
    assert outcome.test_status == status, outcome.to_dict()
    assert outcome.status == status
    assert outcome.cleared_files == []
    assert tracker.debt_file.read_bytes() == before


@pytest.mark.parametrize("selection", ["node", "keyword", "ini", "mixed-skip"])
def test_selected_or_partially_skipped_test_file_remains_pending(
    tmp_path: Path, selection: str
) -> None:
    tracker = _project(tmp_path)
    if selection == "node":
        _config(tmp_path, args=["-q", "test_first.py::test_first"])
    elif selection == "keyword":
        _config(tmp_path, args=["-q", "test_first.py", "-k", "first"])
    elif selection == "ini":
        (tmp_path / "pytest.ini").write_text("[pytest]\naddopts = -k first\n", encoding="utf-8")
    else:
        (tmp_path / "test_first.py").write_text(
            "import pytest\ndef test_first():\n    assert True\n"
            "@pytest.mark.skip(reason='unavailable')\ndef test_second():\n    assert True\n",
            encoding="utf-8",
        )
    before = tracker.debt_file.read_bytes()
    outcome = DebtVerificationService(tmp_path).run()
    assert outcome.test_status == ExtensionStatus.PASS, outcome.to_dict()
    assert outcome.cleared_files == []
    assert tracker.debt_file.read_bytes() == before


@pytest.mark.parametrize(
    "stage", ["research", "docs_confirm", "spec", "preview_confirm", "quality", "delivery"]
)
def test_waiting_and_nondevelopment_stages_do_not_start(tmp_path: Path, stage: str) -> None:
    tracker = _project(tmp_path)
    _stage(tmp_path, stage)
    before = tracker.debt_file.read_bytes()
    outcome = DebtVerificationService(tmp_path).run()
    assert outcome.status == ExtensionStatus.BLOCKED
    assert outcome.test_status is None
    assert not outcome.run_id
    assert not (tmp_path / "output/edit-debt-verification").exists()
    assert tracker.debt_file.read_bytes() == before


@pytest.mark.parametrize("missing", ["context", "docs", "spec", "plan", "enabled", "ledger"])
def test_missing_preconditions_do_not_start(tmp_path: Path, missing: str) -> None:
    if missing == "context":
        outcome = DebtVerificationService(tmp_path).run()
    else:
        tracker = _project(tmp_path)
        if missing == "docs":
            (tmp_path / "output/debt-check-prd.md").write_text(
                "# Revised requirement\n", encoding="utf-8"
            )
        elif missing == "spec":
            (tmp_path / ".super-dev/changes/debt-check/tasks.md").write_text(
                "# Tasks\n", encoding="utf-8"
            )
        elif missing == "ledger":
            tracker.debt_file.write_text("{", encoding="utf-8")
        else:
            path = tmp_path / "super-dev.yaml"
            config = yaml.safe_load(path.read_text(encoding="utf-8"))
            if missing == "plan":
                del config["extensions"]["fresh_verification"]
            else:
                config["extensions"]["enabled"] = False
            path.write_text(yaml.safe_dump(config), encoding="utf-8")
        before = tracker.debt_file.read_bytes()
        outcome = DebtVerificationService(tmp_path).run()
        assert tracker.debt_file.read_bytes() == before
    assert outcome.status == ExtensionStatus.BLOCKED, outcome.to_dict()
    assert outcome.test_status is None
    assert not outcome.run_id


@pytest.mark.parametrize("interruption", ["timeout", "cancel"])
def test_real_interrupted_process_keeps_debt(tmp_path: Path, interruption: str) -> None:
    tracker = _project(tmp_path, timeout=1 if interruption == "timeout" else 30)
    (tmp_path / "test_first.py").write_text(
        "import time\ndef test_wait():\n    time.sleep(10)\n", encoding="utf-8"
    )
    before = tracker.debt_file.read_bytes()
    event = Event()
    timer = Timer(0.8, event.set)
    try:
        outcome = DebtVerificationService(tmp_path).run(
            cancel_event=event,
            on_started=(lambda plan: timer.start()) if interruption == "cancel" else None,
        )
    finally:
        timer.cancel()
        if timer.ident is not None:
            timer.join()
    assert outcome.status == ExtensionStatus.BLOCKED, outcome.to_dict()
    assert outcome.test_status == ExtensionStatus.BLOCKED
    assert tracker.debt_file.read_bytes() == before
    report = json.loads((tmp_path / outcome.report).read_text(encoding="utf-8"))
    assert report["batches"]
    assert report["batches"][0]["process_tree_clean"]


@pytest.mark.parametrize("mutation", ["ledger", "code", "plan", "stage", "docs", "spec"])
def test_real_run_does_not_overwrite_later_changes(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, mutation: str
) -> None:
    tracker = _project(tmp_path)
    service = DebtVerificationService(tmp_path)
    original_run = service.service._run_pytest_plan
    before = tracker.debt_file.read_bytes()
    later: list[bytes] = []

    def run_then_edit(**kwargs):
        result = original_run(**kwargs)
        if mutation == "ledger":
            tracker.record_edit("test_second.py")
        elif mutation == "code":
            (tmp_path / "source.py").write_text("VALUE = 2\n", encoding="utf-8")
        elif mutation == "plan":
            _config(tmp_path, plan_id="next-development-check")
        elif mutation == "stage":
            _stage(tmp_path, "quality")
        elif mutation == "docs":
            (tmp_path / "output/debt-check-prd.md").write_text(
                "# New requirements\n", encoding="utf-8"
            )
        else:
            path = tmp_path / ".super-dev/changes/debt-check/plan.md"
            path.write_text(
                path.read_text(encoding="utf-8") + "\nUpdated task context.\n", encoding="utf-8"
            )
        later.append(tracker.debt_file.read_bytes())
        return result

    monkeypatch.setattr(service.service, "_run_pytest_plan", run_then_edit)
    outcome = service.run()
    assert outcome.test_status == ExtensionStatus.PASS, outcome.to_dict()
    assert outcome.status == ExtensionStatus.BLOCKED
    assert outcome.cleared_files == []
    assert tracker.debt_file.read_bytes() == later[0]
    if mutation != "ledger":
        assert tracker.debt_file.read_bytes() == before


def test_nested_project_cannot_use_parent_git_identity(tmp_path: Path) -> None:
    _git_project(tmp_path)
    (tmp_path / ".gitignore").write_text("child/\n", encoding="utf-8")
    root = tmp_path / "child"
    tracker = _project(root)
    before = tracker.debt_file.read_bytes()
    outcome = DebtVerificationService(root).run()
    assert outcome.status == ExtensionStatus.BLOCKED
    assert outcome.test_status is None and not outcome.run_id
    assert "父级 Git" in outcome.message
    assert tracker.debt_file.read_bytes() == before


def test_ignored_pending_file_still_has_its_own_version_check(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    _git_project(tmp_path)
    tracker = _project(tmp_path)
    (tmp_path / ".gitignore").write_text("test_first.py\n", encoding="utf-8")
    service = DebtVerificationService(tmp_path)
    real_run = service.service._run_pytest_plan
    before = tracker.debt_file.read_bytes()

    def run_then_edit(**kwargs):
        result = real_run(**kwargs)
        path = tmp_path / "test_first.py"
        path.write_text(path.read_text(encoding="utf-8") + "\n# Later edit\n", encoding="utf-8")
        return result

    monkeypatch.setattr(service.service, "_run_pytest_plan", run_then_edit)
    result = service.run()
    assert result.test_status == ExtensionStatus.PASS, result.to_dict()
    assert result.status == ExtensionStatus.BLOCKED
    assert tracker.debt_file.read_bytes() == before


def test_missing_current_report_keeps_debt(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    tracker = _project(tmp_path)
    service = DebtVerificationService(tmp_path)
    real_run = service.service._run_pytest_plan
    before = tracker.debt_file.read_bytes()

    def run_with_report_loss(**kwargs):
        result = real_run(**kwargs)
        result.junit_path.unlink()
        return result

    monkeypatch.setattr(service.service, "_run_pytest_plan", run_with_report_loss)
    outcome = service.run()
    assert outcome.status == ExtensionStatus.BLOCKED
    assert tracker.debt_file.read_bytes() == before


@pytest.mark.parametrize("failure", ["evidence", "ledger", "committed", "unreadable"])
def test_save_errors_reconcile_actual_commit(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, failure: str
) -> None:
    tracker = _project(tmp_path)
    before = tracker.debt_file.read_bytes()
    real_write = module.atomic_write_text
    real_read = module._optional_bytes
    failed = False

    def write(path, content, **kwargs):
        nonlocal failed
        selected = path.name == ("execution.json" if failure == "evidence" else "edit-debt.json")
        if selected:
            if failure in {"committed", "unreadable"}:
                real_write(path, content, **kwargs)
            failed = True
            raise OSError("ordinary test I/O failure")
        return real_write(path, content, **kwargs)

    def read(path):
        if failed and failure == "unreadable" and path == tracker.debt_file:
            raise PermissionError("ordinary unavailable read after commit")
        return real_read(path)

    monkeypatch.setattr(module, "atomic_write_text", write)
    monkeypatch.setattr(module, "_optional_bytes", read)
    outcome = DebtVerificationService(tmp_path).run()
    assert outcome.test_status == ExtensionStatus.PASS, outcome.to_dict()
    if failure == "committed":
        assert outcome.status == ExtensionStatus.PASS
        assert outcome.cleared_files == ["test_first.py"]
        assert tracker.load().pending_files == ["test_second.py"]
    elif failure == "unreadable":
        assert outcome.status == ExtensionStatus.BLOCKED
        assert outcome.application_status == "unknown"
        assert outcome.cleared_files is None and outcome.pending_files is None
        assert tracker.load().pending_files == ["test_second.py"]
    else:
        assert outcome.status == ExtensionStatus.BLOCKED
        assert tracker.debt_file.read_bytes() == before


def test_clean_development_result_does_not_grant_project_label(tmp_path: Path) -> None:
    from super_dev.orchestrator.standards_context import resolve_verification_status

    _project(tmp_path, pending=("test_first.py",))
    result = DebtVerificationService(tmp_path).run()
    assert result.status == ExtensionStatus.PASS, result.to_dict()
    assert result.pending_files == []
    status, reason = resolve_verification_status(tmp_path)
    assert status == "not-run", reason


@pytest.mark.parametrize("width", [40, 120])
def test_cli_json_and_readonly_query(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
    width: int,
) -> None:
    from rich.console import Console

    from super_dev.cli import SuperDevCLI

    tracker = _project(tmp_path)
    monkeypatch.chdir(tmp_path)
    cli = SuperDevCLI()
    cli.console = Console(width=width, force_terminal=False)
    assert cli.run(["enforce", "verify-debt", "--json"]) == 0
    payload = json.loads(capsys.readouterr().out)
    assert payload["test_status"] == "PASS"
    assert payload["cleared_files"] == ["test_first.py"]
    before = tracker.debt_file.read_bytes()
    assert cli.run(["enforce", "check-debt", "--json"]) == 0
    json.loads(capsys.readouterr().out)
    assert tracker.debt_file.read_bytes() == before
    assert cli.run(["enforce", "check-debt", "--clear-verified", "--json"]) == 1
    assert json.loads(capsys.readouterr().out)["cleared"] is False
    assert tracker.debt_file.read_bytes() == before
    assert (
        cli.run(
            ["enforce", "check-debt", "--clear-verified", "--command", "ordinary check", "--json"]
        )
        == 1
    )
    assert json.loads(capsys.readouterr().out)["cleared"] is False
    assert tracker.debt_file.read_bytes() == before
