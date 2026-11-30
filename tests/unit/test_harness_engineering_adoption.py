"""Comprehensive unit & integration tests for LocalHarness / DeepSeek Harness adoption."""

from __future__ import annotations

import base64
import json
from pathlib import Path

import pytest
from fastapi.testclient import TestClient


class TestDocBoundaryAlignment:
    def test_contribution_policy_and_adrs_distinguish_subledger_from_second_state_machine(
        self,
    ) -> None:
        root = Path(__file__).resolve().parents[2]
        policy = (root / "docs" / "CONTRIBUTION_POLICY.md").read_text(encoding="utf-8")
        adr001 = (
            root
            / "docs"
            / "references"
            / "decisions"
            / "ADR-REF-X01-upstream-soft-content-boundaries.md"
        ).read_text(encoding="utf-8")
        sources = (root / "docs" / "REFERENCE_SOURCES.md").read_text(encoding="utf-8")
        ref015 = (root / "docs" / "references" / "reader_wiki" / "REF-X15-local-harness.md").read_text(
            encoding="utf-8"
        )
        adr015 = (
            root
            / "docs"
            / "references"
            / "decisions"
            / "ADR-REF-X15-local-harness-harness-adoption.md"
        ).read_text(encoding="utf-8")

        assert "第二套主开发生命周期状态机" in policy
        assert "parking-lot.json" in policy
        assert "parking-lot.json" in adr001
        assert "REF-X15" in sources
        assert "1.0.1-beta.4" in ref015
        assert "0.2.2-rc.5" in adr015


class TestMechanicalSweepAndScopeRouting:
    def test_detects_broken_imports_stubs_secrets_and_ignores_valid_or_abstract_code(
        self, tmp_path: Path
    ) -> None:
        from super_dev.reviewers.mechanical_sweep import MechanicalSweep

        (tmp_path / "pyproject.toml").write_text(
            '[project]\nname = "demo"\ndependencies = ["rich>=13.0"]\n',
            encoding="utf-8",
        )
        (tmp_path / "package.json").write_text(
            json.dumps({"dependencies": {"react": "^19.0.0"}}),
            encoding="utf-8",
        )
        pkg = tmp_path / "src" / "app"
        pkg.mkdir(parents=True)
        (pkg / "__init__.py").write_text("", encoding="utf-8")
        (pkg / "helper.py").write_text("VALUE = 1\n", encoding="utf-8")
        (pkg / "good.py").write_text(
            "from abc import ABC, abstractmethod\n"
            "import rich\n"
            "from .helper import VALUE\n\n"
            "class Base(ABC):\n"
            "    @abstractmethod\n"
            "    def run(self) -> int:\n"
            "        raise NotImplementedError\n\n"
            "PATTERN = r'AKIA[0-9A-Z]{16}'  # example placeholder\n",
            encoding="utf-8",
        )
        (pkg / "bad.py").write_text(
            "import missing_declared_dep\n"
            "from .ghost import missing_fn\n"
            "# TODO: wire real handler\n"
            "def broken() -> None:\n"
            "    raise NotImplementedError('stub')\n"
            "LEAK = 'AKIAIOSFODNN7REALKEY1'\n",
            encoding="utf-8",
        )
        (pkg / "ui.tsx").write_text(
            "import React from 'react';\n"
            "import nonexistentPkg from 'hallucinated-npm-pkg';\n"
            "import { missing } from './nope';\n",
            encoding="utf-8",
        )

        report = MechanicalSweep(tmp_path).scan()
        ids = {f.rule_id for f in report.findings}
        assert not report.passed
        assert "SWEEP-IMPORT-BROKEN" in ids
        assert "SWEEP-IMPORT-UNDECLARED" in ids
        assert "SWEEP-PLACEHOLDER-STUB" in ids
        assert "SWEEP-PLACEHOLDER-COMMENT" in ids
        assert "SWEEP-SECRET-LEAK" in ids
        assert not any(f.file.endswith("good.py") for f in report.findings)

    def test_changed_scope_routing_and_validation_rule_integration(self, tmp_path: Path) -> None:
        from super_dev.reviewers.mechanical_sweep import select_affected_checks
        from super_dev.reviewers.validation_rules import ValidationRuleEngine

        (tmp_path / "super-dev.yaml").write_text("name: demo\n", encoding="utf-8")
        (tmp_path / "app").mkdir()
        (tmp_path / "app" / "__init__.py").write_text("", encoding="utf-8")
        (tmp_path / "app" / "core.py").write_text(
            "def core() -> int:\n    return 1\n", encoding="utf-8"
        )
        (tmp_path / "app" / "service.py").write_text(
            "from app.core import core\n\ndef work() -> int:\n    return core()\n",
            encoding="utf-8",
        )
        (tmp_path / "tests").mkdir()
        (tmp_path / "tests" / "test_service.py").write_text(
            "def test_ok() -> None:\n    assert True\n", encoding="utf-8"
        )

        impact = select_affected_checks(tmp_path, ["app/core.py"])
        assert "app/core.py" in impact.affected_files
        assert "app/service.py" in impact.affected_files
        assert "tests/test_service.py" in impact.affected_tests

        (tmp_path / "app" / "broken.py").write_text(
            "def stub_only() -> None:\n    raise NotImplementedError('stub')\n",
            encoding="utf-8",
        )
        engine = ValidationRuleEngine(tmp_path)
        val_warn = engine.validate("quality", {"project_dir": str(tmp_path)})
        mech_001_warn = next(r for r in val_warn.results if r.rule_id == "MECH-001")
        mech_002_warn = next(r for r in val_warn.results if r.rule_id == "MECH-002")
        assert mech_001_warn.passed is True
        assert mech_002_warn.passed is False
        assert mech_002_warn.severity == "high"

        (tmp_path / "app" / "broken.py").write_text(
            "from .no_such_mod import x\n", encoding="utf-8"
        )
        val_report = engine.validate("quality", {"project_dir": str(tmp_path)})
        mech_res = next(r for r in val_report.results if r.rule_id == "MECH-001")
        assert mech_res.passed is False
        assert mech_res.severity == "critical"
        assert val_report.passed is False


class TestEditDebtMultiHostHooksAndReorient:
    def test_edit_debt_policy_drift_and_clear_on_verify(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        from super_dev.cli import SuperDevCLI
        from super_dev.enforcement.edit_debt import EditDebtTracker
        from super_dev.enforcement.hook_runner import run_hook_event
        from super_dev.policy.manager import PipelinePolicy, PipelinePolicyManager

        monkeypatch.chdir(tmp_path)
        PipelinePolicyManager(tmp_path).save(
            PipelinePolicy(
                edit_check_policy="enforce",
                max_unverified_files=2,
                drift_reminder_interval=2,
            )
        )
        run_hook_event(tmp_path, event="post-edit", file_path="src/a.py")
        second = run_hook_event(tmp_path, event="post-edit", file_path="src/b.py")
        assert second["details"]["drift_reminder_due"] is True
        assert "Drift Guard" in second["output"]

        blocked = run_hook_event(tmp_path, event="pre-edit", file_path="src/c.py")
        assert blocked["exit_code"] == 2
        assert blocked["details"]["action"] == "block"

        no_clear = run_hook_event(tmp_path, event="post-bash", command="echo hello", exit_code=0)
        assert no_clear["details"]["cleared"] is False

        # Even a genuinely successful ordinary checker is only a notification.
        # It must not clear debt or make the next new edit pass strict policy.
        import subprocess
        import sys

        (tmp_path / ".super-dev/changes/demo").mkdir(parents=True)
        (tmp_path / ".super-dev/workflow-state.json").write_text(
            json.dumps({"active_change_id": "demo"}), encoding="utf-8"
        )
        (tmp_path / "src").mkdir()
        for filename in ("a.py", "b.py"):
            (tmp_path / "src" / filename).write_text("VALUE = 1\n", encoding="utf-8")
        command = f'"{sys.executable}" -m ruff check .'
        payload = {"tool_use_id": "synthetic-ruff", "tool_input": {"command": command}}
        run_hook_event(tmp_path, event="pre-bash", payload=payload)
        proc = subprocess.run(
            [sys.executable, "-m", "ruff", "check", "."],
            cwd=tmp_path,
            capture_output=True,
            text=True,
        )
        assert proc.returncode == 0
        payload["tool_response"] = {"exit_code": proc.returncode, "stdout": proc.stdout}
        cleared = run_hook_event(tmp_path, event="post-bash", payload=payload)
        assert cleared["details"]["cleared"] is False
        assert EditDebtTracker(tmp_path).load().pending_files == ["src/a.py", "src/b.py"]
        assert run_hook_event(tmp_path, event="pre-edit", file_path="src/c.py")["exit_code"] == 2

        run_hook_event(tmp_path, event="post-edit", file_path="src/d.py")
        cli = SuperDevCLI()
        assert cli.run(["enforce", "check-debt", "--json"]) in {0, 1}

    def test_multihost_hooks_install_all_targets(self, tmp_path: Path) -> None:
        from super_dev.enforcement.host_hooks import HostHooksConfigurator

        cfg = HostHooksConfigurator(tmp_path)
        for host in ("claude-code", "codex-cli", "cursor", "gemini-cli", "opencode"):
            target = cfg.install_hooks(host=host)
            assert target.is_file()
            payload = json.loads(target.read_text(encoding="utf-8"))
            assert "SessionStart" in payload["hooks"]
            assert cfg.get_status(host=host)["hooks_installed"] is True

    def test_primary_objective_immutable_and_compact_reorient(self, tmp_path: Path) -> None:
        from super_dev.session.brief import (
            _estimate_tokens,
            build_compact_reorient_card,
            load_primary_objective,
            pin_primary_objective,
        )

        anchor, created = pin_primary_objective(
            tmp_path,
            "Build billing ledger with strict audit trail",
            constraints=["Python 3.10+ only", "Zero second main state machine"],
            work_item_id="billing-v1",
        )
        assert created is True
        kept, updated = pin_primary_objective(tmp_path, "Drift into unrelated chatbot")
        assert updated is False
        assert kept.objective == "Build billing ledger with strict audit trail"

        overwritten, forced = pin_primary_objective(
            tmp_path, "Updated anchor", work_item_id="c1", change_id="c1", force=True
        )
        assert forced is True
        assert overwritten.objective == "Updated anchor"
        assert load_primary_objective(tmp_path) is not None

        change_dir = tmp_path / ".super-dev" / "changes" / "c1"
        change_dir.mkdir(parents=True)
        (change_dir / "tasks.md").write_text(
            "- [x] Done\n- [ ] Wire billing webhook\n", encoding="utf-8"
        )
        (tmp_path / ".super-dev/workflow-state.json").write_text(
            json.dumps({"active_change_id": "c1"}), encoding="utf-8"
        )
        card = build_compact_reorient_card(tmp_path, max_tokens=800)
        assert "Updated anchor" in card
        assert "Wire billing webhook" in card
        assert _estimate_tokens(card) <= 800


class TestStandardsMemoryRepairAndFTS5RepoMap:
    def test_manifest_standards_honesty_and_pusher_integration(self, tmp_path: Path) -> None:
        from super_dev.orchestrator.knowledge_pusher import KnowledgePusher
        from super_dev.orchestrator.standards_context import build_standards_card

        (tmp_path / "pyproject.toml").write_text('[project]\nname="x"\n', encoding="utf-8")
        (tmp_path / "go.mod").write_text("module example.com/demo\n", encoding="utf-8")
        (tmp_path / "Cargo.toml").write_text('[package]\nname="demo"\n', encoding="utf-8")
        card_unverified = build_standards_card(tmp_path)
        assert "[verification: not-run]" in card_unverified
        assert "go.mod" in card_unverified and "Cargo.toml" in card_unverified

        card_command_only = build_standards_card(tmp_path, verified_commands=["pytest -q"])
        assert "[verification: not-run]" in card_command_only

        knowledge_dir = tmp_path / "knowledge"
        knowledge_dir.mkdir()
        push = KnowledgePusher(knowledge_dir).push("backend")
        assert "[verification: not-run]" in push.manifest_standards
        assert "[verification: not-run]" in push.to_prompt_injection()

    def test_memory_propose_approve_repair_capsule_and_untrusted_recall(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        from super_dev.extensions.repair_capsule import RepairTransitionTracker
        from super_dev.memory.store import MemoryStore, format_untrusted_recall
        from super_dev.web.api import app

        monkeypatch.chdir(tmp_path)
        monkeypatch.setenv("SUPER_DEV_API_KEY", "test-api-key")
        store = MemoryStore(tmp_path / ".super-dev" / "memory")
        tracker = RepairTransitionTracker(tmp_path)
        tracker.record_run(
            check_name="ruff",
            status="FAIL",
            summary="Leak path C:\\Users\\alice\\secret sk-1234567890abcdefghij in lint",
            changed_files=["app/api.py"],
            memory_store=store,
        )
        capsules = tracker.record_run(
            check_name="ruff",
            status="PASS",
            summary="ruff clean",
            fix_pattern="Remove unused import and sort imports",
            changed_files=["app/api.py"],
            memory_store=store,
        )
        assert len(capsules) == 1
        assert "sk-1234567890" not in capsules[0].failed_summary
        assert "<USER_HOME>" in capsules[0].failed_summary

        proposals = store.list_proposals(status="proposed")
        assert len(proposals) == 1
        assert store.list_all() == []

        client = TestClient(app)
        resp_list = client.get(
            "/api/memory/proposals",
            params={"project_dir": "."},
            headers={"X-Super-Dev-Key": "test-api-key"},
        )
        assert resp_list.status_code == 200
        assert resp_list.json()["proposed_count"] == 1

        resp_approve = client.post(
            f"/api/memory/proposals/{proposals[0].filename}/approve",
            params={"project_dir": "."},
            headers={"X-Super-Dev-Key": "test-api-key"},
        )
        assert resp_approve.status_code == 200
        assert resp_approve.json()["approved_count"] == 1
        assert resp_approve.json()["proposed_count"] == 0

        recalled = format_untrusted_recall(store.list_all())
        assert (
            '<historical-experience trust="untrusted-reference" verify-against-source="required">'
            in recalled
        )

    def test_incremental_fts5_knowledge_and_repomap_sha256_staleness(self, tmp_path: Path) -> None:
        from super_dev.analyzer.repo_map import RepoMapBuilder
        from super_dev.orchestrator.knowledge import KnowledgeAugmenter

        kb_dir = tmp_path / "knowledge"
        kb_dir.mkdir()
        note = kb_dir / "cart-guide.md"
        note.write_text("# 购物车指南\n\n支持购物车结算与并发库存扣减。\n", encoding="utf-8")

        augmenter = KnowledgeAugmenter(tmp_path, web_enabled=False)
        res = augmenter.augment("电商购物车结算设计")
        assert any(item["title"] == "cart-guide" for item in res["local_knowledge"])
        db_file = tmp_path / ".super-dev" / "knowledge-index.db"
        assert db_file.is_file()
        stats_second = augmenter.sync_local_fts_index()
        assert stats_second["fts_enabled"] == 1
        assert stats_second["updated"] == 0

        (tmp_path / "main.py").write_text("print('v1')\n", encoding="utf-8")
        builder = RepoMapBuilder(tmp_path)
        rm_report = builder.build()
        assert "main.py" in rm_report.source_anchors
        builder.write(rm_report)
        assert RepoMapBuilder.detect_stale_anchors(tmp_path) == []

        (tmp_path / "main.py").write_text("print('v2')\n", encoding="utf-8")
        assert RepoMapBuilder.detect_stale_anchors(tmp_path) == ["main.py"]


class TestSurfaceIntentAndWebMarkupAPI:
    def test_orthogonal_surface_intent_advisor_and_ui_review(self, tmp_path: Path) -> None:
        from super_dev.design.ui_intelligence import UIIntelligenceAdvisor
        from super_dev.reviewers.ui_review import UIReviewReviewer

        rec = UIIntelligenceAdvisor().recommend(
            description="Enterprise billing dashboard and workbench",
            frontend="react",
            product_type="saas",
            industry="fintech",
            style="professional",
        )
        assert rec["surface_intent"] == "operate"
        assert (
            isinstance(rec["page_surface_intents"], list) and len(rec["page_surface_intents"]) >= 1
        )

        (tmp_path / "super-dev.yaml").write_text(
            "name: demo\nfrontend: react\ndescription: SaaS admin dashboard\n",
            encoding="utf-8",
        )
        output_dir = tmp_path / "output" / "frontend"
        output_dir.mkdir(parents=True)
        (output_dir / "index.html").write_text(
            "<html><body><section class='hero'><h1>Big Hero</h1>"
            "<div class='testimonial'>Quote</div><div class='pricing'>Price</div>"
            "</section></body></html>",
            encoding="utf-8",
        )
        reviewer = UIReviewReviewer(
            project_dir=tmp_path, name="demo", tech_stack={"frontend": "react"}
        )
        report = reviewer.review()
        assert report.alignment_summary["surface_intent"]["expected_intent"] == "operate"
        assert any("Operate" in f.title for f in report.findings)

    def test_web_ui_feedback_annotation_endpoint_and_canvas_markup(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        from super_dev.web.api import app

        root = Path(__file__).resolve().parents[2]
        index_html = (root / "super_dev" / "web" / "frontend" / "dist" / "index.html").read_text(
            encoding="utf-8"
        )
        assert "saveUIFeedbackAnnotation" in index_html
        assert 'ref="annotatorCanvas"' in index_html

        monkeypatch.chdir(tmp_path)
        monkeypatch.setenv("SUPER_DEV_API_KEY", "test-api-key")
        client = TestClient(app)
        from tests.support.ui_evidence_inputs import synthetic_png

        png_1x1 = base64.b64encode(synthetic_png(1, 1)).decode("ascii")
        resp = client.post(
            "/api/ui-feedback/annotations",
            params={"project_dir": "."},
            headers={"X-Super-Dev-Key": "test-api-key"},
            json={
                "run_id": "run-1",
                "page_url": "/dashboard",
                "surface_intent": "operate",
                "note": "Compress header padding",
                "image_data_url": f"data:image/png;base64,{png_1x1}",
                "shapes": [{"tool": "rect", "x": 10, "y": 10, "w": 100, "h": 40}],
            },
        )
        assert resp.status_code == 200
        body = resp.json()
        assert body["saved"] is True
        assert body["count"] == 1
        saved_png = tmp_path / body["annotation"]["image_path"]
        assert saved_png.is_file()
