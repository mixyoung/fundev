"""Normal selection, filesystem aliases, interruption and report I/O regressions."""

from __future__ import annotations

import json
import os
import signal
import subprocess
import sys
from pathlib import Path

import pytest

from super_dev.enforcement.debt_verification import (
    DebtVerificationOutcome,
    DebtVerificationService,
)
from super_dev.extensions import executor as executor_module
from super_dev.extensions.executor import StructuredExecutor
from super_dev.extensions.models import CommandSpec, ExtensionStatus
from tests.unit.test_edit_debt_verification import _project


@pytest.mark.parametrize("selection", ["hidden-ini", "conftest"])
def test_quiet_selected_run_never_settles_whole_file(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, selection: str
) -> None:
    monkeypatch.setenv("GIT_CEILING_DIRECTORIES", str(tmp_path.parent))
    tracker = _project(tmp_path, args=["-q", "-q", "test_first.py"])
    (tmp_path / "test_first.py").write_text(
        "def test_keep():\n    assert True\ndef test_other():\n    assert True\n",
        encoding="utf-8",
    )
    if selection == "hidden-ini":
        (tmp_path / "pytest.ini").unlink()
        (tmp_path / ".pytest.ini").write_text("[pytest]\naddopts = -q -k keep\n", encoding="utf-8")
    else:
        (tmp_path / "conftest.py").write_text(
            "def pytest_collection_modifyitems(config, items):\n"
            "    removed = items[1:]\n    del items[1:]\n"
            "    config.hook.pytest_deselected(items=removed)\n",
            encoding="utf-8",
        )
    before = tracker.debt_file.read_bytes()
    outcome = DebtVerificationService(tmp_path).run()
    assert outcome.test_status == ExtensionStatus.PASS, outcome.to_dict()
    assert outcome.cleared_files == []
    assert tracker.debt_file.read_bytes() == before


def test_capture_directory_alias_is_rejected_before_any_capture(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    project, outside = tmp_path / "project", tmp_path / "outside"
    monkeypatch.setenv("GIT_CEILING_DIRECTORIES", str(tmp_path))
    tracker = _project(project)
    outside.mkdir()
    marker = outside / "keep.txt"
    marker.write_bytes(b"unchanged")
    capture = project / ".super-dev/extensions/command-captures"
    capture.parent.mkdir(parents=True, exist_ok=True)
    junction = False
    try:
        capture.symlink_to(outside, target_is_directory=True)
    except OSError:
        if os.name != "nt":
            pytest.skip("directory links unavailable")
        made = subprocess.run(
            ["cmd", "/d", "/c", "mklink", "/J", str(capture), str(outside)],
            capture_output=True,
            check=False,
        )
        if made.returncode:
            pytest.skip("directory junction unavailable")
        junction = True
    real_capture = executor_module.tempfile.TemporaryFile
    captures: list[object] = []

    def observed_capture(*args, **kwargs):
        captures.append(kwargs.get("dir"))
        return real_capture(*args, **kwargs)

    monkeypatch.setattr(executor_module.tempfile, "TemporaryFile", observed_capture)
    before = tracker.debt_file.read_bytes()
    try:
        outcome = DebtVerificationService(project).run()
        assert outcome.status == ExtensionStatus.BLOCKED, outcome.to_dict()
        assert captures == []
        assert tracker.debt_file.read_bytes() == before
        assert marker.read_bytes() == b"unchanged"
        assert sorted(path.name for path in outside.iterdir()) == ["keep.txt"]
    finally:
        if junction:
            capture.rmdir()
        else:
            capture.unlink()


@pytest.mark.parametrize("test_fails", [False, True])
def test_aggregate_io_failure_still_records_execution(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, test_fails: bool
) -> None:
    monkeypatch.setenv("GIT_CEILING_DIRECTORIES", str(tmp_path.parent))
    tracker = _project(tmp_path, isolate=True)
    if test_fails:
        (tmp_path / "test_first.py").write_text(
            "def test_failure():\n    assert False\n", encoding="utf-8"
        )
    service = DebtVerificationService(tmp_path)

    def failed_report(*_args, **_kwargs):
        raise OSError("ordinary aggregate write failure")

    monkeypatch.setattr(service.service, "_aggregate_junit", failed_report)
    before = tracker.debt_file.read_bytes()
    outcome = service.run()
    expected = ExtensionStatus.FAIL if test_fails else ExtensionStatus.BLOCKED
    assert outcome.test_status == expected, outcome.to_dict()
    assert outcome.status == expected
    assert outcome.report
    report = json.loads((tmp_path / outcome.report).read_text(encoding="utf-8"))
    assert report["batches"]
    assert report["test_status"] != "NOT_RUN"
    assert "aggregate" in " ".join(report["blocking_findings"])
    assert tracker.debt_file.read_bytes() == before


def test_keyboard_interrupt_cleans_real_process(tmp_path: Path) -> None:
    processes: list[subprocess.Popen] = []
    original_popen = executor_module.subprocess.Popen

    def popen(*args, **kwargs):
        process = original_popen(*args, **kwargs)
        processes.append(process)
        return process

    def interrupted(_elapsed: float) -> None:
        raise KeyboardInterrupt

    result = None
    with pytest.MonkeyPatch.context() as patch:
        patch.setattr(executor_module.subprocess, "Popen", popen)
        try:
            result = StructuredExecutor(project_dir=tmp_path).run(
                CommandSpec(
                    executable=Path(sys.executable).resolve(),
                    args=("-c", "import time; time.sleep(30)"),
                    cwd=tmp_path,
                    timeout_seconds=5,
                    progress_interval_seconds=0.01,
                    progress_callback=interrupted,
                )
            )
        except KeyboardInterrupt:
            pass
        finally:
            alive_before_cleanup = [p for p in processes if p.poll() is None]
            for process in alive_before_cleanup:
                process.kill()
                process.wait(timeout=5)
    assert result is not None, "interrupt escaped without an execution receipt"
    assert result.status == ExtensionStatus.BLOCKED
    assert result.cancelled and result.process_tree_clean
    assert not alive_before_cleanup


def test_cli_sigint_sets_cancellation_and_restores_handler(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    from super_dev.cli import SuperDevCLI

    previous = signal.getsignal(signal.SIGINT)
    events = []

    def run(self, *, cancel_event=None, on_started=None):
        events.append(cancel_event)
        if cancel_event is not None:
            signal.raise_signal(signal.SIGINT)
        return DebtVerificationOutcome(message="cancelled fixture")

    monkeypatch.setattr(DebtVerificationService, "run", run)
    monkeypatch.chdir(tmp_path)
    assert SuperDevCLI().run(["enforce", "verify-debt", "--json"]) == 1
    json.loads(capsys.readouterr().out)
    assert events and events[0] is not None and events[0].is_set()
    assert signal.getsignal(signal.SIGINT) == previous


@pytest.mark.parametrize("damage", ["missing", "invalid", "wrong-id"])
def test_collection_receipt_loss_keeps_execution_and_debt(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, damage: str
) -> None:
    monkeypatch.setenv("GIT_CEILING_DIRECTORIES", str(tmp_path.parent))
    tracker = _project(tmp_path)
    service = DebtVerificationService(tmp_path)
    real_run = service.service._run_pytest_plan
    before = tracker.debt_file.read_bytes()

    def run_then_lose_receipt(**kwargs):
        result = real_run(**kwargs)
        path = result.batches[0].collection_path
        assert path is not None
        if damage == "missing":
            path.unlink()
        elif damage == "invalid":
            path.write_text("{", encoding="utf-8")
        else:
            data = json.loads(path.read_text(encoding="utf-8"))
            data["receipt_id"] = "old-unrelated-run"
            path.write_text(json.dumps(data), encoding="utf-8")
        return result

    monkeypatch.setattr(service.service, "_run_pytest_plan", run_then_lose_receipt)
    outcome = service.run()
    assert outcome.test_status == ExtensionStatus.PASS, outcome.to_dict()
    assert outcome.status == ExtensionStatus.BLOCKED
    assert outcome.cleared_files == []
    assert outcome.report
    assert tracker.debt_file.read_bytes() == before


def test_quiet_complete_collection_can_settle_file(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setenv("GIT_CEILING_DIRECTORIES", str(tmp_path.parent))
    tracker = _project(tmp_path, args=["-q", "-q", "test_first.py"])
    outcome = DebtVerificationService(tmp_path).run()
    assert outcome.status == ExtensionStatus.PASS, outcome.to_dict()
    assert outcome.cleared_files == ["test_first.py"]
    report = json.loads((tmp_path / outcome.report).read_text(encoding="utf-8"))
    collection_path = (tmp_path / outcome.report).parent / report["batches"][0]["collection"]
    collection = json.loads(collection_path.read_text(encoding="utf-8"))
    assert collection["collected"] == collection["selected"] == ["test_first.py::test_first"]
    assert collection["deselected"] == 0
    assert tracker.load().pending_files == ["test_second.py"]


@pytest.mark.parametrize("test_fails", [False, True])
def test_later_edit_is_reflected_in_returned_pending_snapshot(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, test_fails: bool
) -> None:
    monkeypatch.setenv("GIT_CEILING_DIRECTORIES", str(tmp_path.parent))
    tracker = _project(tmp_path)
    if test_fails:
        (tmp_path / "test_first.py").write_text(
            "def test_failure():\n    assert False\n", encoding="utf-8"
        )
    service = DebtVerificationService(tmp_path)
    real_run = service.service._run_pytest_plan

    def run_then_edit(**kwargs):
        result = real_run(**kwargs)
        (tmp_path / "source.py").write_text("VALUE = 2\n", encoding="utf-8")
        tracker.record_edit("source.py")
        return result

    monkeypatch.setattr(service.service, "_run_pytest_plan", run_then_edit)
    outcome = service.run()
    assert outcome.status == (ExtensionStatus.FAIL if test_fails else ExtensionStatus.BLOCKED)
    assert outcome.cleared_files == []
    assert outcome.pending_files == tracker.load().pending_files
    assert "source.py" in outcome.pending_files
