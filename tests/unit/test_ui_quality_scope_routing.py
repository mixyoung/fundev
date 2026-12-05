"""Quality routing tests; mocked identity isolates routing, never real acceptance."""

import json
from types import SimpleNamespace

import pytest

from super_dev.evidence_contract import EvidenceStatus
from super_dev.reviewers.quality_gate import QualityGateChecker
from super_dev.reviewers.quality_gate_models import CheckStatus
from super_dev.reviewers.ui_review_evidence import RUNTIME, SOURCE, UIResult, UIReviewEvidence


@pytest.mark.parametrize(
    "source_status,expected",
    [
        (EvidenceStatus.PASS, CheckStatus.PASSED),
        (EvidenceStatus.FAIL, CheckStatus.FAILED),
        (EvidenceStatus.BLOCKED, CheckStatus.BLOCKED),
        (EvidenceStatus.NOT_APPLICABLE, CheckStatus.BLOCKED),
    ],
)
def test_quality_scoped_contract_routes_the_bound_source_result(
    tmp_path, monkeypatch, source_status, expected
):
    (tmp_path / "super-dev.yaml").write_text(
        "name: scoped\nplatform: web\nfrontend: react\nbackend: none\n", encoding="utf-8"
    )
    out = tmp_path / "output"
    out.mkdir()
    (out / "scoped-ui-contract.json").write_text(
        json.dumps(
            {
                "surface_intent": "operate",
                "review_scope": {
                    "version": 1,
                    "platforms": ["web"],
                    "rationale": "Confirmed product scope in this synthetic routing test.",
                },
            }
        ),
        encoding="utf-8",
    )
    binding = {
        "work_item_id": "synthetic-scoped",
        "candidate_digest": "synthetic-current",
        "uiux_sha256": "synthetic-uiux",
        "contract_sha256": "synthetic-contract",
    }
    monkeypatch.setattr(UIReviewEvidence, "capture_binding", lambda self: binding)
    checker = QualityGateChecker(tmp_path, "scoped", {"frontend": "react", "platform": "web"})
    # A runtime entry precedes the source deliberately: routing must use kind, not index.
    checker.latest_ui_review_report = SimpleNamespace(
        results=(
            UIResult(
                RUNTIME,
                EvidenceStatus.BLOCKED,
                "not_run",
                "No browser execution in this unit test.",
            ),
            UIResult(
                SOURCE,
                source_status,
                "synthetic-routing",
                "Synthetic source result only.",
                payload={**binding, "score": 100},
            ),
        )
    )
    result = checker._check_ui_contract_execution()
    assert result.status is expected
    assert checker.latest_ui_review_report.results[0].status is EvidenceStatus.BLOCKED
    assert "style_direction" not in result.details  # Do not re-run a divergent legacy schema.


@pytest.mark.parametrize("fault", ["stale", "unconfirmed", "invalid-scope", "no-scope"])
def test_scoped_quality_never_accepts_stale_unconfirmed_or_invalid_inputs(
    tmp_path, monkeypatch, fault
):
    (tmp_path / "super-dev.yaml").write_text(
        "name: scoped\nplatform: web\nfrontend: react\nbackend: none\n", encoding="utf-8"
    )
    out = tmp_path / "output"
    out.mkdir()
    contract = {
        "surface_intent": "operate",
        "review_scope": {
            "version": 1,
            "platforms": ["web"],
            "rationale": "Explicit synthetic scope.",
        },
    }
    if fault == "invalid-scope":
        contract["review_scope"]["platforms"] = ["desktop"]
    elif fault == "no-scope":
        contract.pop("review_scope")
    (out / "scoped-ui-contract.json").write_text(json.dumps(contract), encoding="utf-8")
    binding = {
        "work_item_id": "synthetic-scoped",
        "candidate_digest": "synthetic-current",
        "uiux_sha256": "synthetic-uiux",
        "contract_sha256": "synthetic-contract",
    }

    def capture(self):
        if fault == "unconfirmed":
            raise ValueError("Synthetic document confirmation absent")
        return binding

    monkeypatch.setattr(UIReviewEvidence, "capture_binding", capture)
    checker = QualityGateChecker(tmp_path, "scoped", {"frontend": "react", "platform": "web"})
    source_binding = (
        {**binding, "candidate_digest": "synthetic-old"} if fault == "stale" else binding
    )
    checker.latest_ui_review_report = SimpleNamespace(
        results=(
            UIResult(
                SOURCE,
                EvidenceStatus.PASS,
                "synthetic",
                "Not an actual acceptance result.",
                payload={**source_binding, "score": 100},
            ),
        )
    )
    result = checker._check_ui_contract_execution()
    assert result.status in {CheckStatus.FAILED, CheckStatus.BLOCKED}
