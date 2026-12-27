"""Product normalization and repository enforcement regression tests."""

from __future__ import annotations

import json
from pathlib import Path

import pytest
import yaml
from fastapi.testclient import TestClient

from fundev.normalization import COMMAND, REGISTER, STAGES, inspect_project
from fundev.web.api import app

ROOT = Path(__file__).resolve().parents[2]


def put(root: Path, name: str, body: str) -> Path:
    path = root / name
    path.parent.mkdir(exist_ok=True, parents=True)
    path.write_text(body, encoding="utf-8")
    return path


def example(root: Path) -> dict:
    from fundev.normalization import example_register

    obj = example_register()
    files = {
        "docs/requirements.md": "SYNC-01 同步任务",
        "docs/help.md": "启动同步任务",
        "docs/architecture.md": "SYNC-01",
        "docs/ui.md": "SYNC-01",
        "config.json": '{"sync":{"limit":20}}',
        "client.json": '{"batchSize":20}',
        "server.yaml": "batch:\n  size: 20\n",
        "src/sync.py": "def synchronize(): pass",
        "tests/test_sync.py": "def test_batch_limit(): pass",
        "templates/sync.txt": "template",
        "generated/sync.txt": "template",
        "fundev.yaml": "name: demo\nfrontend: none\n",
        REGISTER: json.dumps(obj),
    }
    for name, body in files.items():
        put(root, name, body)
    return obj


def test_contract_round_trip(tmp_path):
    example(tmp_path)
    result = inspect_project(tmp_path)
    assert result.status == "checked" and len(result.checks) == 4
    assert tmp_path / "docs/ui.md" in result.dependencies
    assert "SYNC-01" in result.markdown() and not result.findings
    put(tmp_path, "client.json", '{"batchSize":"20"}')
    put(tmp_path, "generated/sync.txt", "modified copy")
    put(tmp_path, "docs/help.md", "新建同步作业")
    bad = inspect_project(tmp_path)
    assert bad.status == "failed"
    assert {x["rule"] for x in bad.findings} == {"sync.limit", "sync.template", "sync.name"}
    put(tmp_path, "src/sync.py", "def renamed(): pass")
    assert inspect_project(tmp_path).status == "blocked"


@pytest.mark.parametrize(
    "name", ["../x", "C:/outside", "/etc/outside", "a/../b", "\\\\host\\file", "missing.md"]
)
def test_unsafe_or_missing_targets_are_blocked(tmp_path, name):
    obj = example(tmp_path)
    obj["rules"][0]["files"] = [name]
    put(tmp_path, REGISTER, json.dumps(obj))
    assert inspect_project(tmp_path).status == "blocked"


def test_unsafe_link_and_duplicate_declared_facts(tmp_path):
    example(tmp_path)
    put(tmp_path, "client.json", '{"batchSize":20,"batchSize":20}')
    assert inspect_project(tmp_path).status == "blocked"
    put(tmp_path, "client.json", '{"batchSize":20}')
    put(tmp_path, "server.yaml", "batch:\n  size: 20\n  size: 20")
    assert inspect_project(tmp_path).status == "blocked"
    put(tmp_path, "server.yaml", "batch:\n  size: 20")
    assert inspect_project(tmp_path).status == "checked"


def test_links_are_blocked(tmp_path, monkeypatch):
    example(tmp_path)
    copy = tmp_path / "generated/sync.txt"
    copy.unlink()
    try:
        copy.symlink_to(tmp_path / "templates/sync.txt")
    except OSError:
        # Windows without link privileges still exercises the same fail-closed branch.
        from fundev import normalization

        original = normalization.ensure_plain_path
        copy.write_bytes(b"template")

        def reject_link(path):
            if path == copy:
                raise ValueError("reparse point")
            return original(path)

        monkeypatch.setattr(normalization, "ensure_plain_path", reject_link)
    assert inspect_project(tmp_path).status == "blocked"


def test_exception_is_scoped_visible_and_cannot_hide_bad_inputs(tmp_path):
    obj = example(tmp_path)
    put(tmp_path, "docs/help.md", "同步作业")
    obj["exceptions"] = [{"rule": "sync.name", "target": "docs/help.md", "reason": "迁移帮助"}]
    put(tmp_path, REGISTER, json.dumps(obj))
    result = inspect_project(tmp_path)
    assert result.status == "checked" and "迁移帮助" in result.markdown()
    put(tmp_path, "server.yaml", "batch: {size: 99}")
    assert inspect_project(tmp_path).status == "failed"
    (tmp_path / "docs/help.md").unlink()
    assert inspect_project(tmp_path).status == "blocked"


def test_no_unearned_pass_and_invalid_contract(tmp_path):
    assert inspect_project(tmp_path).status == "unregistered"
    for raw in ("", "{}", "{", '{"version":1,"rules":[]}', '{"version":true,"rules":[]}'):
        put(tmp_path, REGISTER, raw)
        assert inspect_project(tmp_path).status == "blocked"
    obj = example(tmp_path)
    obj["rules"].append(obj["rules"][1])
    put(tmp_path, REGISTER, json.dumps(obj))
    assert inspect_project(tmp_path).status == "failed"


def test_design_contract_drift(tmp_path):
    from fundev.web.design_catalog import design_context
    from fundev.web.design_changes import DesignChange, Selection, prepare, transact

    put(tmp_path, "fundev.yaml", "name: demo\nfrontend: react\n")
    put(tmp_path, "output/demo-uiux.md", "# demo")
    draft = Selection(
        product="dashboard",
        intent="operate",
        screen="操作",
        audience="开发",
        reference="linear.app",
        palette="Ocean Blue",
        font="SaaS Clean",
        layout="Master Detail",
        style="Dark Mode",
        density="compact",
        radius=6,
    )
    req = DesignChange(
        revision=design_context(tmp_path)["revision"], selection=draft, acknowledged=True
    )
    req.plan_id = prepare(tmp_path, req)["id"]
    transact(tmp_path, req)
    assert inspect_project(tmp_path).status == "checked"
    path = tmp_path / "output/demo-ui-contract.json"
    data = json.loads(path.read_bytes())
    data["color_palette"]["primary"] = "#123456"
    data["generated_design_system"]["spacing"]["row"] = "99px"
    data["design_tokens"]["css_variables"] = ""
    path.write_text(json.dumps(data), encoding="utf-8")
    result = inspect_project(tmp_path)
    assert result.status == "failed"
    assert len(result.findings) >= 3
    assert inspect_project(tmp_path, frontend=False).status == "unregistered"
    path.unlink()
    assert inspect_project(tmp_path).status == "blocked"


def test_web_and_cli_agree_without_writes(tmp_path, monkeypatch, capsys):
    from fundev.cli import FundevCLI

    example(tmp_path)
    monkeypatch.chdir(tmp_path)
    monkeypatch.setenv("FUNDEV_API_KEY", "norm-test")
    put(tmp_path, "client.json", '{"batchSize":77}')
    assert FundevCLI().run(["quality", "--type", "normalization", "--json"]) == 1
    result = json.loads(capsys.readouterr().out)
    assert result["status"] == "failed" and "77" not in str(result)
    with TestClient(app) as client:
        assert client.get("/api/normalization").status_code == 401
        client.headers["X-Fundev-Key"] = "norm-test"
        assert client.get("/api/normalization").json() == result
        assert client.get("/api/v1/normalization?project_dir=..").status_code == 400
    assert not (tmp_path / "output").exists()


def test_stage_guidance_propagates_to_both_modes():
    from fundev.skills.skill_template import SkillTemplate

    for host in ("codex", "claude-code", "deepseek-harness"):
        for name in ("fundev", "fundev-jam"):
            text = SkillTemplate.for_builtin(name, host).render(host)
            assert text.count(COMMAND) == 1
            assert all(description in text for _, description in STAGES.values())
            assert "scripts/check_normalization.py" not in text


def test_required_ci_and_preflight_are_strict():
    workflow = yaml.load(
        (ROOT / ".github/workflows/ci.yml").read_text(encoding="utf-8"), Loader=yaml.BaseLoader
    )
    job = workflow["jobs"]["contribution-policy"]
    assert all("continue-on-error" not in row for row in job["steps"])
    assert any(row.get("run") == "python scripts/check_normalization.py" for row in job["steps"])
    shell = (ROOT / "scripts/preflight.sh").read_text(encoding="utf8")
    lines = [line for line in shell.splitlines() if "scripts/check_normalization.py" in line]
    assert (
        len(lines) == 1
        and lines[0].startswith('run_check "normalization"')
        and "--warn" not in lines[0]
    )
    assert inspect_project(ROOT).status == "checked"


def test_high_score_cannot_hide_conflict_and_exceptions_do_not_add_points(tmp_path, monkeypatch):
    from fundev.reviewers.quality_gate import CheckStatus, QualityCheck, QualityGateChecker

    example(tmp_path)
    checker = QualityGateChecker(
        project_dir=tmp_path,
        name="demo",
        tech_stack={"frontend": "none", "backend": "python"},
        threshold_override=80,
    )
    for method in (
        "_check_testing",
        "_check_code_quality",
        "_check_documentation",
        "_check_compliance_artifacts",
    ):
        monkeypatch.setattr(checker, method, lambda: [])
    monkeypatch.setattr(checker, "_check_security", lambda _: [])
    monkeypatch.setattr(checker, "_check_performance", lambda _: [])
    monkeypatch.setattr(checker, "_calculate_weighted_score", lambda checks: 100.0)
    checker._rule_engine = None
    put(tmp_path, "client.json", '{"batchSize":99}')
    report = checker.check()
    assert report.weighted_score == 100 and not report.passed
    assert any("[normalization]" in msg for msg in report.critical_failures)
    assert report.to_dict()["normalization"]["status"] == "failed"
    assert "client.json#/batchSize" in report.to_markdown()
    independent = QualityCheck("test", "testing", "fixture", CheckStatus.PASSED, 80)
    n = next(c for c in report.checks if c.category == "normalization")
    assert checker._calculate_total_score([independent, n]) == 80
    assert QualityGateChecker._calculate_weighted_score(checker, [independent, n]) == 80
    (tmp_path / "client.json").unlink()
    blocked = checker.check()
    assert not blocked.passed and any(c.category == "normalization" for c in blocked.blocked_checks)


def test_drift_blocks_delivery_and_release_and_invalidates_old_evidence(tmp_path):
    from fundev.deployers.delivery import DeliveryPackager
    from fundev.evidence_identity import build_evidence_identity
    from fundev.release_readiness import ReleaseReadinessEvaluator
    from fundev.reviewers.fresh_verification_evidence import (
        quality_evidence_dependency_paths,
        stored_quality_evidence_dependencies,
    )

    example(tmp_path)
    paths = quality_evidence_dependency_paths(
        tmp_path, project_name="demo", frontend_required=False, include_fresh_verification=False
    )
    assert tmp_path / REGISTER in paths and tmp_path / "client.json" in paths
    previous = {
        "evidence_identity": build_evidence_identity(
            tmp_path, artifact_name="quality-gate", dependencies=paths
        )
    }
    put(tmp_path, "client.json", '{"batchSize":33}')
    assert stored_quality_evidence_dependencies(tmp_path, previous)[1] != "matched"
    item = ReleaseReadinessEvaluator(tmp_path, persist_artifacts=False)._check_compliance_closure()
    assert not item.passed and "归一性" in item.detail
    report = DeliveryPackager(tmp_path, "demo").package()
    assert report["status"] == "incomplete" and "sync.limit" in str(report)


def test_stage_outputs_and_non_ui_path(tmp_path, monkeypatch):
    from fundev.creators.document_generator import DocumentGenerator
    from fundev.enforcement.pre_code_gate import PreCodeGate

    monkeypatch.chdir(tmp_path)
    gen = DocumentGenerator("demo", "test", frontend="react")
    assert STAGES["requirements"][1] in gen.generate_prd()
    assert STAGES["architecture"][1] in gen.generate_architecture()
    assert STAGES["design"][1] in gen.generate_uiux()
    assert STAGES["design"][1] in gen.generate_ui_contract()["normalization_guidance"]
    raw = PreCodeGate()._build_checklist(frontend="none", backend="python")
    assert STAGES["code"][1] in raw and STAGES["tests"][1] in raw
    assert STAGES["design"][1] not in raw


def test_example_is_read_only_and_has_no_repository_requirements(tmp_path, monkeypatch, capsys):
    from fundev.cli import FundevCLI
    from fundev.normalization import example_register

    monkeypatch.chdir(tmp_path)
    assert FundevCLI().run(["quality", "--type", "normalization", "--example"]) == 0
    body = capsys.readouterr().out
    assert json.loads(body) == example_register()
    assert "CONTRIBUTION_POLICY" not in body
    assert not (tmp_path / REGISTER).exists()


def test_cycles_and_competing_owners_cannot_be_waived(tmp_path):
    obj = example(tmp_path)
    obj["rules"].append(
        {
            "id": "reverse",
            "kind": "fact",
            "source": "client.json#/batchSize",
            "targets": ["config.json#/sync/limit"],
        }
    )
    put(tmp_path, REGISTER, json.dumps(obj))
    assert inspect_project(tmp_path).status == "failed"
    obj["rules"].pop()
    obj["exceptions"] = [
        {"rule": "sync.limit", "target": "config.json#/sync/limit", "reason": "not a consumer"}
    ]
    put(tmp_path, REGISTER, json.dumps(obj))
    assert inspect_project(tmp_path).status == "blocked"
