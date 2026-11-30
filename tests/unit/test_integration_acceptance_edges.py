"""Bounded regressions found during the final combined-branch acceptance."""

from pathlib import Path

from super_dev.orchestrator import standards_context
from super_dev.orchestrator.knowledge_pusher import KnowledgePusher
from super_dev.reviewers.test_integrity import IGNORE_DIRS, TestIntegrityChecker


def test_dynamic_standards_refresh_preserves_unchanged_cache_identity(tmp_path, monkeypatch):
    knowledge = tmp_path / "knowledge"
    knowledge.mkdir()
    monkeypatch.setattr(standards_context, "build_standards_card", lambda *_: "first")
    pusher = KnowledgePusher(knowledge)
    first = pusher.push("qa")
    assert pusher.push("qa") is first
    monkeypatch.setattr(standards_context, "build_standards_card", lambda *_: "second")
    second = pusher.push("qa")
    assert second is not first
    assert second.manifest_standards == "second"
    assert first.manifest_standards == "first"
    assert pusher.push("qa") is second


def test_integrity_excluded_subtrees_are_pruned_before_enumeration(tmp_path, monkeypatch):
    import os

    live = tmp_path / "tests" / "test_live.py"
    live.parent.mkdir()
    live.write_text("def test_live():\n    assert 1 == 1\n", encoding="utf-8")
    for name in IGNORE_DIRS:
        ignored = tmp_path / name / "nested" / "test_excluded.py"
        ignored.parent.mkdir(parents=True)
        ignored.write_text("def test_excluded():\n    pass\n", encoding="utf-8")
    visited = []
    original_scandir = os.scandir
    original_rglob = Path.rglob

    def record_scandir(path):
        visited.append(Path(path))
        return original_scandir(path)

    def record_rglob(path, *args, **kwargs):
        for entry in original_rglob(path, *args, **kwargs):
            visited.append(entry)
            yield entry

    # pathlib can bind scandir at import time; trace its yielded entries too.
    monkeypatch.setattr(os, "scandir", record_scandir)
    monkeypatch.setattr(Path, "rglob", record_rglob)
    report = TestIntegrityChecker.scan_project(tmp_path)
    assert report.passed
    assert report.scanned_files_count == 1
    assert visited, "The traversal probe must observe the actual enumeration"
    assert not any(
        set(path.relative_to(tmp_path).parts) & IGNORE_DIRS for path in visited
    ), "Excluded trees must not be traversed before filtering their test files"


def test_generated_artifact_copies_do_not_replace_current_test_sources(tmp_path):
    current = tmp_path / "tests" / "test_current.py"
    historical = tmp_path / "output" / "archived-run" / "test_historical.py"
    for path in (current, historical):
        path.parent.mkdir(parents=True)
        path.write_text("def test_empty():\n    pass\n", encoding="utf-8")
    report = TestIntegrityChecker.scan_project(tmp_path)
    assert not report.passed  # The real source test remains blocking.
    assert report.scanned_files_count == 1
    assert {v.file_path for v in report.blocking_violations} == {str(current)}
