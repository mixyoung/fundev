"""Explicit pytest input for the disposable browser fixture, run before preview approval."""

from pathlib import Path

from fundev.evidence_contract import EvidenceStatus
from fundev.reviewers.ui_review_evidence import RUNTIME, UIReviewEvidence


def test_browser_matrix():
    project = Path.cwd()
    assert (project / ".release-smoke-fixture").is_file()
    result = UIReviewEvidence(project, "release-smoke").result(RUNTIME)
    assert result.status == EvidenceStatus.PASS, result.detail
