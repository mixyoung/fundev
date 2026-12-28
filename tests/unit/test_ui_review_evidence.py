"""UI evidence boundary: synthetic records never stand in for real host testing."""

from pathlib import Path

import pytest

from fundev.evidence_contract import EvidenceStatus
from fundev.proof_pack import ProofPackBuilder
from fundev.release_readiness import ReleaseReadinessEvaluator
from fundev.reviewers.quality_gate import CheckStatus, QualityGateChecker
from fundev.reviewers.ui_review_evidence import (
    RUNTIME,
    SOURCE,
    VISUAL,
    UIReviewEvidence,
    aggregate_ui_status,
)
from fundev.workflow_guard import WorkflowGateError, require_preview_confirmation
from tests.support.ui_evidence_inputs import (
    FIXTURE,
    browser_record,
    create_ui_project,
    dump,
    publish_browser,
    publish_source,
    publish_vision,
    ref,
    vision_record,
)


def test_evidence_read_enforces_size_across_chunks(tmp_path: Path, monkeypatch):
    limit = 64 * 1024 + 3
    monkeypatch.setattr("fundev.reviewers.ui_review_evidence._MAX_FILE", limit)
    evidence = UIReviewEvidence(tmp_path, FIXTURE)
    path = tmp_path / "capture"
    path.write_bytes(b"a" * limit)
    assert evidence._bytes(path) == b"a" * limit
    path.write_bytes(b"a" * (limit + 1))
    with pytest.raises(ValueError):
        evidence._bytes(path)
    path.write_bytes(b"")
    assert evidence._bytes(path, allow_empty=True) == b""
    with pytest.raises(ValueError):
        evidence._bytes(path)


def test_no_reading_is_not_visual_pass_or_failure(tmp_path: Path):
    evidence = create_ui_project(tmp_path)
    publish_browser(evidence)
    publish_source(evidence)
    aggregate = UIReviewEvidence(tmp_path, FIXTURE)
    assert aggregate.result(SOURCE).status is EvidenceStatus.PASS
    assert aggregate.result(RUNTIME).status is EvidenceStatus.PASS
    assert aggregate.result(VISUAL).status is EvidenceStatus.BLOCKED
    assert aggregate_ui_status(aggregate.results()) is EvidenceStatus.BLOCKED
    pack = ProofPackBuilder(tmp_path, persist_artifacts=False)
    assert pack._frontend_runtime_artifact().status == "ready"
    assert pack._ui_review_artifact().details["status"] == "BLOCKED"
    closure = ReleaseReadinessEvaluator(tmp_path)._check_delivery_closure()
    assert not closure.passed
    assert closure.evidence["ui_results"][VISUAL]["status"] == "BLOCKED"
    quality = QualityGateChecker(tmp_path, FIXTURE, {"frontend": "react", "platform": "web"})
    quality._check_ui_review()
    assert quality.latest_ui_review_report.to_dict()["results"][VISUAL]["status"] == "BLOCKED"


@pytest.mark.parametrize("producer", ["host_model", "vision_tool"])
def test_complete_synthetic_bundle_still_requires_user_preview(tmp_path: Path, producer: str):
    evidence = create_ui_project(tmp_path)
    raw = publish_browser(evidence)
    publish_vision(evidence, raw["pages"], producer_kind=producer)
    publish_source(evidence)
    results = evidence.results()
    assert aggregate_ui_status(results) is EvidenceStatus.PASS
    assert evidence.result(VISUAL).payload["producer"]["kind"] == producer
    assert (
        ProofPackBuilder(tmp_path, persist_artifacts=False)._ui_review_artifact().status == "ready"
    )
    with pytest.raises(WorkflowGateError, match="预览尚未确认"):
        require_preview_confirmation(tmp_path, action="test independent preview gate")


def test_real_findings_take_precedence_over_uncovered(tmp_path: Path):
    evidence = create_ui_project(tmp_path)
    raw = publish_browser(evidence, mobile=False)
    publish_vision(evidence, raw["pages"], fail=True)
    assert evidence.result(RUNTIME).status is EvidenceStatus.BLOCKED
    visual = evidence.result(VISUAL)
    assert visual.status is EvidenceStatus.FAIL
    assert visual.payload["uncovered"]
    assert visual.payload["findings"][0]["location"]
    assert aggregate_ui_status(evidence.results()) is EvidenceStatus.FAIL
    report = QualityGateChecker(tmp_path, FIXTURE, {"frontend": "react", "platform": "web"})
    assert report._check_ui_review().status is CheckStatus.FAILED


@pytest.mark.parametrize("content_type", ["text", "path", "ocr", "pixels"])
def test_partial_capability_cannot_claim_visual_pass(tmp_path: Path, content_type: str):
    evidence = create_ui_project(tmp_path)
    raw = publish_browser(evidence)
    publish_vision(evidence, raw["pages"], content_type=content_type)
    result = evidence.result(VISUAL)
    assert result.status is EvidenceStatus.BLOCKED
    assert result.reason == "visual_coverage"


@pytest.mark.parametrize(
    "changed_input", ["code", "shot", "input_log", "response", "uiux", "contract"]
)
def test_changed_input_invalidates_visual_result(tmp_path: Path, changed_input: str):
    evidence = create_ui_project(tmp_path)
    raw = publish_browser(evidence)
    publish_vision(evidence, raw["pages"])
    assert evidence.result(VISUAL).status is EvidenceStatus.PASS
    paths = {
        "code": tmp_path / "frontend/index.html",
        "shot": evidence.output / raw["pages"][0]["file"]["path"].removeprefix("output/"),
        "input_log": evidence.output / "ui-review/image-input.json",
        "response": evidence.output / "ui-review/image-response.json",
        "uiux": evidence.uiux,
        "contract": evidence.contract,
    }
    path = paths[changed_input]
    path.write_bytes(path.read_bytes() + b"\n ")
    assert UIReviewEvidence(tmp_path, FIXTURE).result(VISUAL).status is EvidenceStatus.BLOCKED


def test_host_input_from_another_work_item_cannot_be_published(tmp_path: Path):
    evidence = create_ui_project(tmp_path)
    path, receipt = browser_record(evidence)
    receipt["binding"]["work_item_id"] = "different-fixture"
    dump(path, receipt)
    with pytest.raises(ValueError, match="不属于当前工作项"):
        evidence.record_host_result(RUNTIME, path.relative_to(tmp_path).as_posix())
    assert evidence.result(RUNTIME).status is EvidenceStatus.BLOCKED


def test_legacy_pixel_pass_is_not_visual_evidence(tmp_path: Path):
    evidence = create_ui_project(tmp_path)
    dump(
        evidence.path(VISUAL),
        {"passed": True, "vision_used": True, "screenshot_visual_judge": {"passed": True}},
    )
    assert evidence.result(VISUAL).status is EvidenceStatus.BLOCKED
    assert evidence.result(VISUAL).reason == "legacy"


def test_blocked_result_envelope_is_not_fail(tmp_path: Path):
    evidence = create_ui_project(tmp_path)
    raw = publish_browser(evidence, mobile=False)
    publish_vision(evidence, raw["pages"])
    content = evidence._json(evidence.path(VISUAL))
    assert content["passed"] is False
    assert content["status"] == content["evidence_envelope"]["status"] == "BLOCKED"


@pytest.mark.parametrize(
    "reason", ["no_image_capability", "image_transfer_failed", "tool_unavailable"]
)
def test_explicit_capability_gap_retains_other_evidence(tmp_path: Path, reason: str):
    evidence = create_ui_project(tmp_path)
    publish_source(evidence)
    raw = publish_browser(evidence)
    path, report = vision_record(evidence, raw["pages"])
    dump(path, {**report, "blocked_reason": reason, "input_record": {}, "observations": []})
    evidence.record_host_result(VISUAL, path.relative_to(tmp_path).as_posix())
    source, runtime, visual = evidence.results()
    assert source.status is runtime.status is EvidenceStatus.PASS
    assert visual.status is EvidenceStatus.BLOCKED and visual.reason == reason


@pytest.mark.parametrize("gap", ["text_block", "derivation", "response", "vague"])
def test_picture_event_and_specific_response_are_required(tmp_path: Path, gap: str):
    evidence = create_ui_project(tmp_path)
    runtime = publish_browser(evidence)
    path, report = vision_record(evidence, runtime["pages"])
    if gap in {"text_block", "derivation"}:
        input_path = tmp_path / report["input_record"]["path"]
        inputs = evidence._json(input_path)
        for attachment in inputs["attachments"]:
            if gap == "derivation":
                attachment["derivation"] = {
                    "operation": "crop",
                    "original_sha256": attachment["sha256"],
                }
            else:
                event_path = tmp_path / attachment["input_event"]["path"]
                event = evidence._json(event_path)
                dump(
                    event_path,
                    {**event, "content": [{"type": "text", "text": attachment["sha256"]}]},
                )
                attachment["input_event"] = ref(tmp_path, event_path)
        report["input_record"] = ref(tmp_path, dump(input_path, inputs))
    elif gap == "response":
        report.pop("response_record")
    else:
        for observation in report["observations"]:
            observation["observation"] = "已检查"
    dump(path, report)
    evidence.record_host_result(VISUAL, path.relative_to(tmp_path).as_posix())
    assert evidence.result(VISUAL).status is EvidenceStatus.BLOCKED
    assert evidence.result(VISUAL).reason == (
        "image_response_missing" if gap == "response" else "visual_coverage"
    )


def test_source_probe_and_navigation_do_not_prove_browser_interaction(tmp_path: Path):
    evidence = create_ui_project(tmp_path)
    path, record = browser_record(evidence)
    for page in record["pages"]:
        page["steps"] = page["steps"][:1]
    dump(path, record)
    result = evidence.record_host_result(RUNTIME, path.relative_to(tmp_path).as_posix())
    assert result.status is EvidenceStatus.BLOCKED and result.reason == "browser_coverage"
    assert result.payload["uncovered"]


def test_browser_navigation_failure_can_be_reported_without_a_screenshot(tmp_path: Path):
    evidence = create_ui_project(tmp_path)
    path, record = browser_record(evidence, mobile=False)
    for page in record["pages"]:
        page.pop("file")
        page["steps"][0].update(status="FAIL", observed="Browser received HTTP 500")
        page["steps"] = page["steps"][:1]
    dump(path, record)
    result = evidence.record_host_result(RUNTIME, path.relative_to(tmp_path).as_posix())
    assert result.status is EvidenceStatus.FAIL and result.reason == "browser_failed"
    assert result.payload["findings"][0]["observed"] == "Browser received HTTP 500"


def test_non_ui_does_not_open_ui_artifacts(tmp_path: Path):
    evidence = UIReviewEvidence(tmp_path, FIXTURE, required=False)
    assert aggregate_ui_status(evidence.results()) is EvidenceStatus.NOT_APPLICABLE
    assert not (tmp_path / "output").exists()


@pytest.mark.parametrize(
    "frontend,device,producer,url",
    [
        ("desktop", "desktop", "desktop_runtime", "file:///app/index.html"),
        ("miniapp", "mobile", "miniapp_runtime", "miniapp://home"),
        ("react-native", "mobile", "native_runtime", "app://home"),
        ("flutter", "mobile", "native_runtime", "app://home"),
    ],
)
def test_confirmed_platform_scope_is_not_forced_into_http_dual_device(
    tmp_path: Path,
    frontend: str,
    device: str,
    producer: str,
    url: str,
):
    from fundev.workflow_guard import save_bound_docs_confirmation

    evidence = create_ui_project(tmp_path)
    (tmp_path / "fundev.yaml").write_text(
        f"name: {FIXTURE}\nplatform: {frontend if frontend in {'desktop', 'miniapp'} else 'mobile'}\nfrontend: {frontend}\nbackend: none\n",
        encoding="utf-8",
    )
    contract = evidence._json(evidence.contract)
    contract["verification_handoff"] = {
        "runtime_targets": [
            {
                "device": device,
                "width": 375 if device == "mobile" else 1280,
                "height": 800,
                "producer_kind": producer,
                "url_schemes": [url.split(":")[0]],
            }
        ]
    }
    dump(evidence.contract, contract)
    save_bound_docs_confirmation(tmp_path, {"status": "confirmed", "actor": "pytest"})
    evidence = UIReviewEvidence(tmp_path, FIXTURE)
    assert {target[1] for target in evidence._matrix()} == {device}
    path, record = browser_record(evidence)
    record["producer"]["kind"] = producer
    for page in record["pages"]:
        page["url"] = url
    dump(path, record)
    assert (
        evidence.record_host_result(RUNTIME, path.relative_to(tmp_path).as_posix()).status
        is EvidenceStatus.PASS
    )
    from fundev.web.api import _current_ui_screenshot

    capture = _current_ui_screenshot(evidence)
    assert capture is not None
    assert capture[0].is_file()


@pytest.mark.asyncio
async def test_stale_ui_summary_link_is_history_and_get_remains_read_only(
    tmp_path: Path, monkeypatch
):
    from fundev.reviewers.ui_review import UIReviewReport
    from fundev.reviewers.ui_review_output import write_ui_review_artifacts
    from fundev.web import api

    evidence = create_ui_project(tmp_path)
    pages = publish_browser(evidence, workflow_run_id="synthetic-run")["pages"]
    publish_source(evidence)
    publish_vision(evidence, pages)
    report = UIReviewReport(FIXTURE, 98, results=evidence.results())
    paths = write_ui_review_artifacts(tmp_path, FIXTURE, report)
    assert UIReviewEvidence(tmp_path, FIXTURE).report_links()["report_path"] == str(
        paths["markdown"]
    )
    publish_vision(evidence, pages, fail=True)
    monkeypatch.setattr(api, "_resolve_run_project_dir", lambda *_: ({}, tmp_path))

    def snapshot():
        return {
            str(p): (p.read_bytes(), p.stat().st_mtime_ns)
            for p in tmp_path.rglob("*")
            if p.is_file()
        }

    before = snapshot()
    result = await api.get_workflow_ui_review("synthetic-run", str(tmp_path))
    assert result["summary"]["status"] == "FAIL"
    assert result["report_path"] == ""
    assert result["summary"]["historical_report_path"] == str(paths["markdown"])
    pack = ProofPackBuilder(tmp_path, persist_artifacts=False)._ui_review_artifact()
    assert pack.path == ""
    assert pack.details["historical_json_path"] == str(paths["json"])
    assert snapshot() == before


# Integration-review regressions. All receipts below are synthetic, not host acceptance.
@pytest.mark.parametrize("mutation", ["opposite", "missing_dimension", "unstructured"])
def test_raw_visual_response_cannot_be_overridden(tmp_path: Path, mutation: str):
    evidence = create_ui_project(tmp_path)
    browser = publish_browser(evidence)
    path, record = vision_record(evidence, browser["pages"])
    response_path = tmp_path / record["response_record"]["path"]
    response = evidence._json(response_path)
    if mutation == "opposite":
        response["content"][0].update(status="FAIL", observation="Status covers the note")
    elif mutation == "missing_dimension":
        response["content"].pop()
    else:
        response["content"] = "FAIL: status covers the note; do not approve."
    record["response_record"] = ref(tmp_path, dump(response_path, response))
    dump(path, record)
    result = evidence.record_host_result(VISUAL, path.relative_to(tmp_path).as_posix())
    assert result.status is not EvidenceStatus.PASS
    assert UIReviewEvidence(tmp_path, FIXTURE).result(VISUAL).status is not EvidenceStatus.PASS


@pytest.mark.parametrize("location", ["output/frontend/app.js", "frontend/app.js"])
def test_source_publication_rejects_changed_scanned_bytes(tmp_path: Path, location: str):
    evidence = create_ui_project(tmp_path)
    source = tmp_path / location
    source.parent.mkdir(parents=True, exist_ok=True)
    source.write_text("const before = 1;", encoding="utf-8")
    evidence = UIReviewEvidence(tmp_path, FIXTURE)
    result = evidence.source_result(
        status=EvidenceStatus.PASS,
        detail="synthetic scan",
        score=100,
        findings=[],
        alignment={},
        files=[source],
    )
    source.write_text("const after_without_scan = 2;", encoding="utf-8")
    with pytest.raises(ValueError):
        evidence.save_source(result)
    assert not evidence.path(SOURCE).exists()


@pytest.mark.parametrize("mutation", ["state", "page"])
def test_confirmed_ui_matrix_cannot_shrink(tmp_path: Path, mutation: str):
    from fundev.workflow_guard import docs_gate_status, save_bound_docs_confirmation

    evidence = create_ui_project(tmp_path)
    contract = evidence._json(evidence.contract)
    contract["screen_recipes"].append({"id": "settings", "required_states": ["error"]})
    contract["screen_recipes"][0]["required_states"].append("error")
    dump(evidence.contract, contract)
    save_bound_docs_confirmation(tmp_path, {"status": "confirmed", "actor": "pytest"})
    if mutation == "state":
        contract["screen_recipes"][0]["required_states"].remove("error")
    else:
        contract["screen_recipes"].pop()
    dump(evidence.contract, contract)
    assert docs_gate_status(tmp_path)["confirmed"] is False
    with pytest.raises(ValueError):
        UIReviewEvidence(tmp_path, FIXTURE).capture_binding()


@pytest.mark.parametrize("location", ["preview.html", "index.html", "frontend/index.html"])
def test_root_preview_runs_the_same_source_rules(tmp_path: Path, location: str):
    from fundev.reviewers.ui_review import UIReviewReviewer

    create_ui_project(tmp_path)
    (tmp_path / "frontend/index.html").unlink()
    (tmp_path / location).write_text("<button>\U0001f680</button>", encoding="utf-8")
    report = UIReviewReviewer(tmp_path, FIXTURE, {"frontend": "react"}).review()
    assert report.alignment_summary["banned_patterns"]["passed"] is False
    assert report.critical_count > 0
    assert report.source_status is EvidenceStatus.FAIL


@pytest.mark.parametrize("complete", [True, False])
@pytest.mark.parametrize("gap", ["emoji_policy", "token_usage", "ui_system_decisions"])
def test_source_mandatory_failures_precede_incomplete(tmp_path: Path, complete: bool, gap: str):
    from fundev.reviewers.ui_review_models import UIReviewReport

    report = UIReviewReport(
        "synthetic", 92, source_complete=complete, alignment_summary={gap: {"passed": False}}
    )
    assert report.source_status is EvidenceStatus.FAIL


def test_legacy_screen_recipe_freeze_marker_remains_supported(tmp_path: Path):
    from fundev.creators.document_generator import DocumentGenerator
    from fundev.reviewers.ui_review import UIReviewReviewer

    evidence = create_ui_project(tmp_path)
    generator = DocumentGenerator(FIXTURE, "企业工作台", frontend="react")
    uiux = generator.generate_uiux().replace(
        "Screen Blueprints（页面蓝图规约）", "Screen Recipes（页面配方冻结）"
    )
    evidence.uiux.write_text(uiux, encoding="utf-8")
    dump(evidence.contract, generator.generate_ui_contract())
    report = UIReviewReviewer(tmp_path, FIXTURE, {"frontend": "react"}).review()
    assert not any(item.title == "UI 系统决策未被完整冻结" for item in report.findings)


def test_surface_intent_without_source_is_unverified(tmp_path: Path):
    from fundev.reviewers.ui_review import UIReviewReport, UIReviewReviewer

    report = UIReviewReport("synthetic", 0)
    UIReviewReviewer(tmp_path, "synthetic", {"frontend": "react"})._apply_surface_intent_checks(
        report
    )
    assert report.alignment_summary["surface_intent"]["passed"] is not True
    assert not report.strengths


def test_mobile_label_cannot_replace_confirmed_viewport(tmp_path: Path):
    evidence = create_ui_project(tmp_path)
    path, record = browser_record(evidence)
    for page in record["pages"]:
        page["viewport"]["width"] = 1280
    dump(path, record)
    with pytest.raises(ValueError):
        evidence.record_host_result(RUNTIME, path.relative_to(tmp_path).as_posix())


@pytest.mark.parametrize("damage", ["signature_only", "truncated", "bad_crc"])
def test_structurally_invalid_screenshot_is_rejected(tmp_path: Path, damage: str):
    evidence = create_ui_project(tmp_path)
    path, record = browser_record(evidence)
    for page in record["pages"]:
        image = tmp_path / page["file"]["path"]
        data = image.read_bytes()
        if damage == "signature_only":
            data = b"\x89PNG\r\n\x1a\nnot-an-imageIEND\xaeB`\x82"
        elif damage == "truncated":
            data = data[:28] + data[-12:]
        else:
            data = data[:29] + bytes([data[29] ^ 1]) + data[30:]
        image.write_bytes(data)
        page["file"] = ref(tmp_path, image)
    dump(path, record)
    with pytest.raises(ValueError):
        evidence.record_host_result(RUNTIME, path.relative_to(tmp_path).as_posix())


def test_connection_refused_is_failure_even_without_resources(tmp_path: Path):
    evidence = create_ui_project(tmp_path)
    path, record = browser_record(evidence, mobile=False)
    for page in record["pages"]:
        page.pop("file")
        page["loaded_files"] = []
        page["steps"] = page["steps"][:1]
        page["steps"][0].update(status="FAIL", observed="net::ERR_CONNECTION_REFUSED")
    dump(path, record)
    result = evidence.record_host_result(RUNTIME, path.relative_to(tmp_path).as_posix())
    assert result.status is EvidenceStatus.FAIL
    assert result.payload["findings"][0]["observed"] == "net::ERR_CONNECTION_REFUSED"
    assert result.payload["uncovered"]


@pytest.mark.parametrize("location", ["src/App.tsx", "src/App.vue", ".next/static/chunks/app.js"])
def test_supported_framework_runtime_assets(tmp_path: Path, location: str):
    evidence = create_ui_project(tmp_path)
    asset = tmp_path / location
    asset.parent.mkdir(parents=True, exist_ok=True)
    asset.write_text("// synthetic loaded module", encoding="utf-8")
    evidence = UIReviewEvidence(tmp_path, FIXTURE)
    publish_browser(evidence, asset=asset)
    assert evidence.result(RUNTIME).status is EvidenceStatus.PASS


@pytest.mark.parametrize("count", [80, 81, 125])
def test_source_scan_has_no_eighty_file_cutoff(tmp_path: Path, count: int):
    from fundev.reviewers.ui_review import UIReviewReviewer

    create_ui_project(tmp_path)
    for index in range(count - 1):
        (tmp_path / "frontend" / f"module-{index:03}.js").write_text(
            "const synthetic = 1;", encoding="utf-8"
        )
    report = UIReviewReviewer(tmp_path, FIXTURE, {"frontend": "react"}).review()
    assert report.source_complete
    assert len(report.source_inputs) >= count
    last = tmp_path / "frontend/zz-violation.html"
    last.write_text("<button>\U0001f680</button>", encoding="utf-8")
    report = UIReviewReviewer(tmp_path, FIXTURE, {"frontend": "react"}).review()
    assert report.critical_count > 0
    assert last in report.source_inputs


def test_empty_source_is_valid_but_empty_receipt_is_not(tmp_path: Path):
    evidence = create_ui_project(tmp_path)
    empty = tmp_path / "frontend/empty.css"
    empty.write_bytes(b"")
    evidence = UIReviewEvidence(tmp_path, FIXTURE)
    result = evidence.source_result(
        status=EvidenceStatus.PASS,
        detail="synthetic scan",
        score=100,
        findings=[],
        alignment={},
        files=[tmp_path / "frontend/index.html", empty],
    )
    assert result.status is EvidenceStatus.PASS
    evidence.save_source(result)
    assert UIReviewEvidence(tmp_path, FIXTURE).result(SOURCE).status is EvidenceStatus.PASS
    receipt = tmp_path / "output/ui-review/empty.json"
    receipt.parent.mkdir(parents=True, exist_ok=True)
    receipt.write_bytes(b"")
    with pytest.raises(ValueError):
        evidence.record_host_result(RUNTIME, receipt.relative_to(tmp_path).as_posix())


@pytest.mark.parametrize("full_page", [False, True])
def test_screenshot_dimensions_accept_recorded_dpr_and_full_page(tmp_path: Path, full_page: bool):
    from tests.support.ui_evidence_inputs import synthetic_png

    evidence = create_ui_project(tmp_path)
    path, record = browser_record(evidence)
    for page in record["pages"]:
        width, height = page["viewport"]["width"], page["viewport"]["height"]
        page["capture"] = {"device_scale_factor": 2, "full_page": full_page}
        if full_page:
            height += 160
            page["capture"].update(content_width=width, content_height=height)
        image = tmp_path / page["file"]["path"]
        image.write_bytes(synthetic_png(width * 2, height * 2))
        page["file"] = ref(tmp_path, image)
    dump(path, record)
    assert (
        evidence.record_host_result(RUNTIME, path.relative_to(tmp_path).as_posix()).status
        is EvidenceStatus.PASS
    )


@pytest.mark.parametrize(
    "location",
    [
        "../outside.js",
        ".env",
        ".hidden/config.js",
        "node_modules/module.js",
        ".next/server/credentials.js",
        "secrets/token.js",
        "src/private.pem",
    ],
)
def test_runtime_assets_keep_private_and_project_boundaries(tmp_path: Path, location: str):
    evidence = create_ui_project(tmp_path)
    if ".." not in location:
        path = tmp_path / location
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text("synthetic negative input", encoding="utf-8")
    with pytest.raises(ValueError):
        evidence._file(location, web_asset=True)


def test_source_scanner_freezes_its_actual_reads(tmp_path: Path):
    from fundev.reviewers.ui_review import UIReviewReviewer
    from fundev.reviewers.ui_review_output import write_ui_review_artifacts

    evidence = create_ui_project(tmp_path)
    source = evidence.output / "frontend/app.js"
    source.parent.mkdir()
    source.write_text("const before = 1;", encoding="utf-8")
    report = UIReviewReviewer(tmp_path, FIXTURE, {"frontend": "react"}).review()
    assert source in report.source_inputs
    assert report.results[0].dependencies
    source.write_text("const changed_after_scan = 2;", encoding="utf-8")
    with pytest.raises(ValueError):
        write_ui_review_artifacts(tmp_path, FIXTURE, report)
    assert not evidence.path(SOURCE).exists()


def test_missing_source_is_not_an_empty_source(tmp_path: Path):
    evidence = create_ui_project(tmp_path)
    result = evidence.source_result(
        status=EvidenceStatus.PASS,
        detail="synthetic",
        score=100,
        findings=[],
        alignment={},
        files=[tmp_path / "frontend/not-present.css"],
    )
    assert result.status is EvidenceStatus.BLOCKED
    evidence.save_source(result)
    assert not evidence.path(SOURCE).exists()


def test_image_structure_accepts_encoded_jpeg_and_rejects_truncation():
    import base64

    from fundev.reviewers.ui_review_evidence import _image_structure
    from tests.support.ui_evidence_inputs import PNG

    # Fixed 2x2 synthetic JPEG from the local Windows encoder; no Pillow dependency.
    jpeg = base64.b64decode(
        "/9j/4AAQSkZJRgABAQEAYABgAAD/2wBDAAgGBgcGBQgHBwcJCQgKDBQNDAsLDBkSEw8UHRofHh0aHBwgJC4nICIs"
        "IxwcKDcpLDAxNDQ0Hyc5PTgyPC4zNDL/2wBDAQkJCQwLDBgNDRgyIRwhMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIy"
        "MjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjL/wAARCAACAAIDASIAAhEBAxEB/8QAHwAAAQUBAQEBAQEAAAAAAAAA"
        "AAECAwQFBgcICQoL/8QAtRAAAgEDAwIEAwUFBAQAAAF9AQIDAAQRBRIhMUEGE1FhByJxFDKBkaEII0KxwRVS0fAk"
        "M2JyggkKFhcYGRolJicoKSo0NTY3ODk6Q0RFRkdISUpTVFVWV1hZWmNkZWZnaGlqc3R1dnd4eXqDhIWGh4iJipKT"
        "lJWWl5iZmqKjpKWmp6ipqrKztLW2t7i5usLDxMXGx8jJytLT1NXW19jZ2uHi4+Tl5ufo6erx8vP09fb3+Pn6/8QA"
        "HwEAAwEBAQEBAQEBAQAAAAAAAAECAwQFBgcICQoL/8QAtREAAgECBAQDBAcFBAQAAQJ3AAECAxEEBSExBhJBUQdh"
        "cRMiMoEIFEKRobHBCSMzUvAVYnLRChYkNOEl8RcYGRomJygpKjU2Nzg5OkNERUZHSElKU1RVVldYWVpjZGVmZ2hp"
        "anN0dXZ3eHl6goOEhYaHiImKkpOUlZaXmJmaoqOkpaanqKmqsrO0tba3uLm6wsPExcbHyMnK0tPU1dbX2Nna4uPk"
        "5ebn6Onq8vP09fb3+Pn6/9oADAMBAAIRAxEAPwD5/ooooA//2Q=="
    )
    assert _image_structure(jpeg, ".jpg") == ("image/jpeg", 2, 2)
    assert _image_structure(PNG, ".png") == ("image/png", 1, 1)
    for bad in (jpeg[:-2], b"\xff\xd8\xffnot-image\xff\xd9", jpeg[:24] + jpeg[-2:]):
        with pytest.raises(ValueError):
            _image_structure(bad, ".jpg")
