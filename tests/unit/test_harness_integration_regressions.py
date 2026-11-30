"""Bounded regressions for the reference integration; all credentials are synthetic."""

from __future__ import annotations

import json
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from super_dev.memory.store import MemoryEntry, MemoryStore


def entry(name: str = "缓存修复", filename: str = "proposal.md") -> MemoryEntry:
    return MemoryEntry(name, "synthetic", "project", filename, "private synthetic note")


@pytest.mark.parametrize("prefix", ["/api", "/api/v1"])
@pytest.mark.parametrize("endpoint", ["memory/proposals", "ui-feedback/annotations"])
def test_u01_private_get_requires_key_and_is_read_only(tmp_path, monkeypatch, prefix, endpoint):
    from super_dev.web.api import app

    monkeypatch.chdir(tmp_path)
    monkeypatch.setenv("SUPER_DEV_API_KEY", "synthetic-local-key")
    client = TestClient(app)
    url = f"{prefix}/{endpoint}"
    before = {p: p.read_bytes() if p.is_file() else None for p in tmp_path.rglob("*")}
    assert client.get(url).status_code == 401
    assert client.get(url, headers={"X-Super-Dev-Key": "wrong"}).status_code == 401
    headers = {"X-Super-Dev-Key": "synthetic-local-key"}
    assert client.get(url, headers=headers).status_code == 200
    assert client.get(url, headers=headers, params={"project_dir": ".."}).status_code == 400
    assert {p: p.read_bytes() if p.is_file() else None for p in tmp_path.rglob("*")} == before


@pytest.mark.parametrize("action", ["approve_proposal", "reject_proposal"])
@pytest.mark.parametrize("kind", ["absolute", "parent", "backslash", "symlink"])
def test_u02_proposal_paths_cannot_touch_outside(tmp_path, monkeypatch, action, kind):
    outside = tmp_path / "outside.md"
    outside.write_text(entry().to_frontmatter_md(), encoding="utf-8")
    store = MemoryStore(tmp_path / "memory")
    store.proposals_dir.mkdir(parents=True)
    filename = {
        "absolute": str(outside),
        "parent": "../../outside.md",
        "backslash": "..\\..\\outside.md",
        "symlink": "linked.md",
    }[kind]
    if kind == "symlink":
        # This Windows host cannot create symlinks (1314); exercise link rejection,
        # not a fictitious OS-level symlink integration test.
        linked = store.proposals_dir / filename
        real_is_symlink = Path.is_symlink
        monkeypatch.setattr(Path, "is_symlink", lambda p: p == linked or real_is_symlink(p))
    before = outside.read_bytes()
    with pytest.raises(ValueError):
        getattr(store, action)(filename)
    assert outside.read_bytes() == before
    assert not (store.memory_dir / "MEMORY.md").exists()


def test_u02_approval_does_not_overwrite_existing_memory(tmp_path):
    store = MemoryStore(tmp_path / "memory")
    store.propose(entry())
    store.save(MemoryEntry("different", "old", "project", "proposal.md", "keep"))
    with pytest.raises((ValueError, FileExistsError)):
        store.approve_proposal("proposal.md")
    assert store.load("proposal.md").content == "keep"
    assert store.load_proposal("proposal.md") is not None


def test_u03_duplicate_and_unicode_proposals_remain_distinct(tmp_path, monkeypatch):
    from super_dev.cli import SuperDevCLI

    monkeypatch.chdir(tmp_path)
    cli = SuperDevCLI()
    names = ["缓存修复", "支付失败", "缓存修复", "Cache 缓存修复"]
    for name in names:
        assert (
            cli.run(
                [
                    "memory",
                    "propose",
                    "--name",
                    name,
                    "--description",
                    "synthetic",
                    "--content",
                    name,
                ]
            )
            == 0
        )
    store = MemoryStore(tmp_path / ".super-dev" / "memory")
    proposals = store.list_proposals()
    assert sorted(p.name for p in proposals) == sorted(names)
    assert len({p.filename for p in proposals}) == 4
    assert store.approve_proposal(proposals[0].filename).status == "approved"
    assert store.reject_proposal(proposals[1].filename).status == "rejected"
    assert len(store.list_proposals()) == 2


def test_u14_separator_secret_redacted_at_both_persistence_exits(tmp_path):
    from super_dev.extensions.repair_capsule import RepairTransitionTracker

    secret = "sk-proj-" + "A" * 25 + "_" + "B" * 25 + "-" + "C" * 25
    store = MemoryStore(tmp_path / ".super-dev" / "memory")
    tracker = RepairTransitionTracker(tmp_path)
    tracker.record_run(check_name="lint", status="FAIL", summary=secret, memory_store=store)
    tracker.record_run(check_name="lint", status="PASS", summary="clean", memory_store=store)
    texts = [tracker.history_file.read_text(encoding="utf-8"), store.list_proposals()[0].content]
    for text in texts:
        assert "REDACTED" in text
        assert not any(part in text for part in ["A" * 25, "B" * 25, "C" * 25])


def bind_work(root, work="demo"):
    (root / ".super-dev" / "changes" / work).mkdir(parents=True, exist_ok=True)
    (root / ".super-dev/workflow-state.json").write_text(
        json.dumps(
            {
                "work_item_id": work,
                "active_change_id": work,
                "artifact_prefix": work,
                "binding_status": "bound",
                "status": "backend",
            }
        ),
        encoding="utf-8",
    )


@pytest.mark.parametrize(
    "command,response",
    [
        ("echo pytest", {"exit_code": 0}),
        ("pytest --version", {"exit_code": 0}),
        ("pytest -q || true", {"exit_code": 0}),
        ("pytest -q", {"interrupted": True}),
        ("pytest -q", {}),
        ("pytest -q", {"exit_code": 1}),
        ("ruff check src/a.py", {"exit_code": 0}),
    ],
)
def test_u04_unbound_or_invalid_receipt_cannot_clear(tmp_path, command, response):
    from super_dev.enforcement.edit_debt import EditDebtTracker
    from super_dev.enforcement.hook_runner import run_hook_event

    tracker = EditDebtTracker(tmp_path)
    tracker.record_edit("src/a.py")
    tracker.record_edit("src/b.py")
    result = run_hook_event(
        tmp_path,
        event="post-bash",
        payload={
            "tool_name": "Bash",
            "tool_input": {"command": command},
            "tool_response": response,
        },
    )
    assert result["details"]["cleared"] is False
    assert tracker.load().pending_files == ["src/a.py", "src/b.py"]


def test_u04_real_scoped_ruff_receipt_and_stale_version(tmp_path):
    import subprocess
    import sys

    from super_dev.enforcement.edit_debt import EditDebtTracker
    from super_dev.enforcement.hook_runner import run_hook_event

    bind_work(tmp_path)
    (tmp_path / "src").mkdir()
    for name in ["a.py", "b.py"]:
        (tmp_path / "src" / name).write_text("VALUE = 1\n", encoding="utf-8")
    tracker = EditDebtTracker(tmp_path)
    for name in ["src/a.py", "src/b.py"]:
        tracker.record_edit(name)
    command = f'"{sys.executable}" -m ruff check src/a.py'
    payload = {
        "tool_use_id": "synthetic-run-1",
        "tool_name": "Bash",
        "tool_input": {"command": command},
    }
    run_hook_event(tmp_path, event="pre-bash", payload=payload)
    proc = subprocess.run(
        [sys.executable, "-m", "ruff", "check", "src/a.py"],
        cwd=tmp_path,
        capture_output=True,
        text=True,
    )
    assert proc.returncode == 0
    payload["tool_response"] = {
        "exit_code": proc.returncode,
        "stdout": proc.stdout,
        "stderr": proc.stderr,
    }
    result = run_hook_event(tmp_path, event="post-bash", payload=payload)
    assert result["details"]["cleared"] is False
    assert tracker.load().pending_files == ["src/a.py", "src/b.py"]
    run_hook_event(tmp_path, event="pre-bash", payload=payload)
    (tmp_path / "src/a.py").write_text("VALUE = 2\n", encoding="utf-8")
    assert (
        run_hook_event(tmp_path, event="post-bash", payload=payload)["details"]["cleared"] is False
    )


def test_u04_cli_command_string_is_not_a_receipt(tmp_path, monkeypatch):
    from super_dev.cli import SuperDevCLI
    from super_dev.enforcement.edit_debt import EditDebtTracker

    monkeypatch.chdir(tmp_path)
    tracker = EditDebtTracker(tmp_path)
    tracker.record_edit("src/a.py")
    before = tracker.debt_file.read_bytes()
    from argparse import Namespace

    assert (
        SuperDevCLI()._cmd_enforce_check_debt(
            Namespace(clear_verified=True, command="pytest -q", json=True, strict=False)
        )
        == 1
    )
    assert tracker.debt_file.read_bytes() == before


def test_u04_u06_real_pytest_receipt_and_work_item_invalidation(tmp_path):
    import subprocess
    import sys

    from super_dev.enforcement.edit_debt import EditDebtTracker
    from super_dev.enforcement.hook_runner import run_hook_event
    from super_dev.orchestrator.standards_context import resolve_verification_status

    bind_work(tmp_path)
    (tmp_path / "test_local.py").write_text(
        "def test_sum():\n    assert 1 + 1 == 2\n", encoding="utf-8"
    )
    tracker = EditDebtTracker(tmp_path)
    tracker.record_edit("test_local.py")
    payload = {
        "tool_use_id": "synthetic-pytest",
        "tool_input": {"command": f'"{sys.executable}" -m pytest -q'},
    }
    run_hook_event(tmp_path, event="pre-bash", payload=payload)
    result = subprocess.run(
        [sys.executable, "-m", "pytest", "-q"], cwd=tmp_path, capture_output=True, text=True
    )
    assert result.returncode == 0
    payload["tool_response"] = {"exit_code": result.returncode, "stdout": result.stdout}
    assert not run_hook_event(tmp_path, event="post-bash", payload=payload)["details"]["cleared"]
    assert tracker.load().pending_files == ["test_local.py"]
    assert resolve_verification_status(tmp_path)[0] == "not-run"
    bind_work(tmp_path, "other")
    assert resolve_verification_status(tmp_path)[0] == "not-run"


def test_u05_corruption_exclusions_and_concurrent_updates(tmp_path):
    from concurrent.futures import ThreadPoolExecutor

    from super_dev.enforcement.edit_debt import EditDebtTracker

    tracker = EditDebtTracker(tmp_path)
    assert tracker.normalize_rel_path(".super-dev/tasks.md") == ""
    assert tracker.normalize_rel_path(".config/tool.py") == ".config/tool.py"
    assert tracker.normalize_rel_path("../outside.py") == ""
    tracker.debt_file.parent.mkdir(exist_ok=True)
    tracker.debt_file.write_text("{interrupted", encoding="utf-8")
    assert not tracker.evaluate_policy(
        policy_mode="enforce", max_unverified_files=1, target_file="new.py"
    )["allowed"]
    assert tracker.evaluate_policy(policy_mode="advise", target_file="new.py")["action"] == "warn"
    assert tracker.evaluate_policy(policy_mode="enforce", target_file="output/research.md")[
        "allowed"
    ]
    tracker.debt_file.unlink()
    with ThreadPoolExecutor(max_workers=4) as executor:
        list(executor.map(tracker.record_edit, [f"src/a{i}.py" for i in range(8)]))
    assert len(tracker.load().pending_files) == 8
    assert tracker.load().total_edits == 8


@pytest.mark.parametrize("digest", [None, "new"])
def test_u06_missing_or_stale_evidence_never_verified(tmp_path, digest):
    from super_dev.orchestrator.standards_context import resolve_verification_status

    bind_work(tmp_path)
    evidence = tmp_path / ".super-dev/extensions/verification-evidence.json"
    evidence.parent.mkdir()
    evidence.write_text(
        json.dumps({"passed": True, "candidate_digest": "old" if digest is None else ""}),
        encoding="utf-8",
    )
    assert resolve_verification_status(tmp_path, candidate_digest=digest)[0] == "not-run"
    assert resolve_verification_status(tmp_path, verified_commands=["pytest -q"])[0] == "not-run"


def test_u06_dynamic_card_not_phase_cached(tmp_path, monkeypatch):
    from super_dev.orchestrator import standards_context
    from super_dev.orchestrator.knowledge_pusher import KnowledgePusher

    (tmp_path / "knowledge").mkdir()
    (tmp_path / "pyproject.toml").write_text('[project]\nname="demo"\n', encoding="utf-8")
    pusher = KnowledgePusher(tmp_path / "knowledge")
    monkeypatch.setattr(standards_context, "build_standards_card", lambda *a, **k: "first")
    assert pusher.push("backend").manifest_standards == "first"
    monkeypatch.setattr(standards_context, "build_standards_card", lambda *a, **k: "second")
    assert pusher.push("backend").manifest_standards == "second"


def test_u07_reorientation_uses_bound_identity_only(tmp_path):
    from super_dev.session.brief import build_compact_reorient_card, pin_primary_objective

    bind_work(tmp_path, "current")
    (tmp_path / ".super-dev/changes/current/tasks.md").write_text(
        "- [ ] CURRENT TASK\n", encoding="utf-8"
    )
    other = tmp_path / ".super-dev/changes/other"
    other.mkdir()
    (other / "tasks.md").write_text("- [ ] UNRELATED TASK\n", encoding="utf-8")
    pin_primary_objective(tmp_path, "OLD OBJECTIVE", work_item_id="old")
    card = build_compact_reorient_card(tmp_path)
    assert "OLD OBJECTIVE" not in card and "UNRELATED TASK" not in card
    assert "CURRENT TASK" in card
    assert "未验证" in card or "受阻" in card
    pin_primary_objective(
        tmp_path, "CURRENT OBJECTIVE", work_item_id="current", change_id="current", force=True
    )
    assert "CURRENT OBJECTIVE" in build_compact_reorient_card(tmp_path)


@pytest.mark.parametrize("severity,passed", [("critical", False), ("high", True), ("medium", True)])
def test_u08_critical_not_offset_by_score(tmp_path, monkeypatch, severity, passed):
    from types import SimpleNamespace

    from super_dev.reviewers.quality_gate import CheckStatus, QualityCheck, QualityGateChecker

    (tmp_path / "super-dev.yaml").write_text(
        "name: demo\nfrontend: none\nplatform: cli\n", encoding="utf-8"
    )
    checker = QualityGateChecker(tmp_path, "demo", {"frontend": "none", "platform": "cli"})
    good = [
        QualityCheck(f"good{i}", "documentation", "good", CheckStatus.PASSED, 100)
        for i in range(40)
    ]
    monkeypatch.setattr(checker, "_check_documentation", lambda: good)
    for method in [
        "_check_security",
        "_check_performance",
        "_check_testing",
        "_check_code_quality",
        "_check_compliance_artifacts",
    ]:
        monkeypatch.setattr(checker, method, lambda *a: [])
    checker._rule_engine = SimpleNamespace(
        rules=[],
        validate=lambda *a: SimpleNamespace(
            results=[
                SimpleNamespace(
                    passed=False,
                    rule_id="MECH-001",
                    severity=severity,
                    message="synthetic",
                    fix_suggestion="fix",
                )
            ]
        ),
    )
    result = checker._check()
    assert result.passed is passed
    assert bool(result.critical_failures) is not passed


def test_u08_high_is_cli_warning(tmp_path, monkeypatch):
    from super_dev.cli import SuperDevCLI

    (tmp_path / "main.py").write_text(
        "def run():\n    raise NotImplementedError\n", encoding="utf-8"
    )
    monkeypatch.chdir(tmp_path)
    assert SuperDevCLI().run(["quality", "--type", "sweep"]) == 0


@pytest.mark.parametrize("changed", [[], ["package.json"], ["uv.lock"], ["deleted.py"]])
def test_u09_changed_fallback_scans_real_sources(tmp_path, monkeypatch, changed):
    from super_dev.cli import SuperDevCLI
    from super_dev.reviewers import mechanical_sweep
    from super_dev.reviewers.validation_rules import ValidationRuleEngine

    (tmp_path / "broken.py").write_text("from .missing import item\n", encoding="utf-8")
    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr(mechanical_sweep, "get_changed_files", lambda *a, **k: changed)
    assert SuperDevCLI().run(["quality", "--type", "sweep", "--scope", "changed"]) == 1
    results = (
        ValidationRuleEngine(tmp_path)
        .validate("quality", {"scope": "changed", "changed_files": changed})
        .results
    )
    assert not next(r for r in results if r.rule_id == "MECH-001").passed


def test_u10_git_collects_nested_unicode_paths_and_rename(tmp_path):
    import subprocess

    from super_dev.reviewers.mechanical_sweep import get_changed_files

    def git(*args):
        proc = subprocess.run(["git", "-C", str(tmp_path), *args], capture_output=True, text=True)
        assert proc.returncode == 0, proc.stderr

    git("init")
    # No commit required; index rename and untracked discovery are sufficient.
    (tmp_path / "old.py").write_text("VALUE = 1\n", encoding="utf-8")
    git("add", "old.py")
    git("mv", "old.py", "新 文件.py")
    newdir = tmp_path / "src/new"
    newdir.mkdir(parents=True)
    (newdir / "中文 文件.py").write_text("VALUE = 2\n", encoding="utf-8")
    paths = get_changed_files(tmp_path)
    assert "src/new/中文 文件.py" in paths
    assert "新 文件.py" in paths


def test_u10_nul_rename_keeps_both_paths(tmp_path, monkeypatch):
    from types import SimpleNamespace

    from super_dev.reviewers import mechanical_sweep

    raw = "R  新 目录/new.py\0旧 目录/old.py\0?? 新 目录/child.py\0".encode()
    monkeypatch.setattr(
        mechanical_sweep.subprocess,
        "run",
        lambda *a, **k: SimpleNamespace(returncode=0, stdout=raw),
    )
    assert mechanical_sweep.get_changed_files(tmp_path) == [
        "新 目录/new.py",
        "旧 目录/old.py",
        "新 目录/child.py",
    ]


def test_s02_placeholder_does_not_hide_another_match():
    from super_dev.reviewers.mechanical_sweep import MechanicalSweep

    source = 'KEYS = ["AKIAIOSFODNN7EXAMPLE", "' + "AKIA" + "B7" * 8 + '"] # example'
    assert len(MechanicalSweep._scan_secrets(rel="app.py", content=source)) == 1


def test_u11_function_import_and_js_lexical_context(tmp_path):
    from super_dev.reviewers.mechanical_sweep import MechanicalSweep

    (tmp_path / "app.py").write_text("def run():\n    from .missing import x\n", encoding="utf-8")
    (tmp_path / "view.ts").write_text(
        '// import x from "./missing";\nconst text = `import x from "./missing";`;\nimport worker from "./worker.ts?worker";\n',
        encoding="utf-8",
    )
    (tmp_path / "worker.ts").write_text("export default 1;\n", encoding="utf-8")
    (tmp_path / "package.json").write_text(
        json.dumps({"devDependencies": {"vite": "^6"}}), encoding="utf-8"
    )
    report = MechanicalSweep(tmp_path).scan()
    assert any(f.file == "app.py" and f.severity == "critical" for f in report.findings)
    assert not any(f.file == "view.ts" and f.category == "import" for f in report.findings)


def test_u11_unreadable_is_incomplete(tmp_path, monkeypatch):
    from super_dev.reviewers.mechanical_sweep import MechanicalSweep
    from super_dev.reviewers.source_inventory import SourceScanError

    source = tmp_path / "main.py"
    source.write_text("VALUE = 1\n", encoding="utf-8")
    real_read = Path.read_text

    def read(path, *args, **kwargs):
        if path == source:
            raise PermissionError("synthetic denied")
        return real_read(path, *args, **kwargs)

    monkeypatch.setattr(Path, "read_text", read)
    with pytest.raises(SourceScanError):
        MechanicalSweep(tmp_path).scan()


@pytest.mark.parametrize(
    "suffix",
    [
        "",
        " # example unrelated",
        " # sample unrelated",
        " # mock unrelated",
        " # pattern unrelated",
    ],
)
def test_s02_unrelated_words_cannot_hide_synthetic_secret(suffix):
    from super_dev.reviewers.mechanical_sweep import MechanicalSweep

    secret = "sk-proj-" + "Ab12Cd34Ef56" * 3
    assert (
        len(MechanicalSweep._scan_secrets(rel="app.py", content=f'KEY = "{secret}"{suffix}')) == 1
    )
    assert not MechanicalSweep._scan_secrets(
        rel="app.py", content='KEY = "sk-your_api_key_here"\nPATTERN = r"AKIA[0-9A-Z]{16}"'
    )


@pytest.mark.parametrize(
    "module", ["super_dev.reviewers.mechanical_sweep", "super_dev.orchestrator.standards_context"]
)
def test_u12_tomli_fallback_without_tomllib(monkeypatch, module):
    import builtins
    import runpy
    import sys

    import tomli

    original = builtins.__import__
    calls = []

    def import_module(name, *args, **kwargs):
        if name == "tomllib":
            raise ModuleNotFoundError("synthetic Python 3.10")
        if name == "tomli":
            calls.append(name)
        return original(name, *args, **kwargs)

    monkeypatch.setattr(builtins, "__import__", import_module)
    monkeypatch.delitem(sys.modules, module, raising=False)
    namespace = runpy.run_module(module, alter_sys=True)
    assert namespace["tomllib"] is tomli
    assert calls


def test_u13_fts_content_digest_deletion_and_unreadable(tmp_path, monkeypatch):
    import os

    from super_dev.orchestrator.knowledge import KnowledgeAugmenter

    knowledge = tmp_path / "knowledge"
    knowledge.mkdir()
    source = knowledge / "policy.md"
    source.write_text("policy OLD", encoding="utf-8")
    augmenter = KnowledgeAugmenter(tmp_path, web_enabled=False)
    assert augmenter.sync_local_fts_index([source])["updated"] == 1
    stat = source.stat()
    source.write_text("policy NEW", encoding="utf-8")
    os.utime(source, ns=(stat.st_atime_ns, stat.st_mtime_ns))
    assert augmenter.sync_local_fts_index([source])["updated"] == 1
    _, bodies = augmenter._query_fts_scores([source], ["policy"])
    assert bodies[source.resolve()] == "policy NEW"
    real_read = Path.read_text

    def read(path, *args, **kwargs):
        if path == source:
            raise PermissionError("synthetic denied")
        return real_read(path, *args, **kwargs)

    with monkeypatch.context() as patch:
        patch.setattr(Path, "read_text", read)
        assert augmenter.sync_local_fts_index([source])["unreadable"] == 1
        assert augmenter._query_fts_scores([source], ["policy"]) == ({}, {})
    augmenter.sync_local_fts_index([source])
    source.unlink()
    assert augmenter.sync_local_fts_index([])["deleted"] == 1


@pytest.mark.parametrize(
    "body",
    [
        {"note": "x" * 4001},
        {"shapes": [{"tool": "text", "text": "x" * 2001}]},
        {"shapes": [{"tool": "brush", "points": [{"x": 1, "y": 2}] * 2001}]},
        {"shapes": [{"tool": "rect"}] * 51},
    ],
)
def test_u15_annotation_schema_bounds_before_save(tmp_path, monkeypatch, body):
    from super_dev.web.api import app

    monkeypatch.chdir(tmp_path)
    monkeypatch.setenv("SUPER_DEV_API_KEY", "synthetic-key")
    response = TestClient(app).post(
        "/api/ui-feedback/annotations", headers={"X-Super-Dev-Key": "synthetic-key"}, json=body
    )
    assert response.status_code == 422
    assert not (tmp_path / ".super-dev/ui-feedback").exists()


def test_u15_total_body_limit_and_invalid_image(tmp_path, monkeypatch):
    import base64

    from super_dev.web.api import app

    monkeypatch.chdir(tmp_path)
    monkeypatch.setenv("SUPER_DEV_API_KEY", "synthetic-key")
    client = TestClient(app)
    headers = {"X-Super-Dev-Key": "synthetic-key", "Content-Type": "application/json"}
    body = b'{"note":"' + b"x" * (8 * 1024 * 1024) + b'"}'
    assert (
        client.post("/api/v1/ui-feedback/annotations", headers=headers, content=body).status_code
        == 413
    )
    response = client.post(
        "/api/ui-feedback/annotations",
        headers=headers,
        json={
            "image_data_url": "data:image/png;base64," + base64.b64encode(b"not an image").decode(),
        },
    )
    assert response.status_code == 400
    assert not (tmp_path / ".super-dev/ui-feedback").exists()


def test_u15_normal_annotation_shapes(tmp_path, monkeypatch):
    from super_dev.web.api import app

    monkeypatch.chdir(tmp_path)
    monkeypatch.setenv("SUPER_DEV_API_KEY", "synthetic-key")
    shapes = [
        {"tool": "rect", "x": 1, "y": 2, "w": -10, "h": 20},
        {"tool": "arrow", "x1": 1, "y1": 2, "x2": 4, "y2": 6},
        {"tool": "brush", "points": [{"x": 1, "y": 2}, {"x": 2, "y": 4}]},
        {"tool": "text", "x": 1, "y": 2, "text": "正常批注"},
    ]
    response = TestClient(app).post(
        "/api/ui-feedback/annotations",
        headers={"X-Super-Dev-Key": "synthetic-key"},
        json={"shapes": shapes},
    )
    assert response.status_code == 200
    saved = json.loads(
        (tmp_path / ".super-dev/ui-feedback/annotations.json").read_text(encoding="utf-8")
    )
    assert [s["tool"] for s in saved[0]["shapes"]] == [s["tool"] for s in shapes]


@pytest.mark.parametrize("host", ["claude-code", "codex-cli", "cursor", "gemini-cli", "opencode"])
def test_s03_posix_hook_argv_literal_shell_probe(tmp_path, monkeypatch, host):
    import os
    import shutil
    import subprocess

    from super_dev.enforcement import host_hooks

    # No hook/host installs and no interpreter is executed. A POSIX shell function
    # reports exactly the argv its parser would pass, including the executable.
    executable = "fake python 'quoted' \"double\" $(printf BAD) `printf BAD`.exe"
    project = Path(str(tmp_path / "literal space 'single' $(printf BAD) `printf BAD`") + '"double"')
    monkeypatch.setattr(host_hooks.sys, "executable", executable)
    hooks = host_hooks.HostHooksConfigurator(project).generate_hooks_config(host)
    commands = [
        h["command"]
        for rules in hooks.values()
        if isinstance(rules, list)
        for rule in rules
        for h in rule["hooks"]
        if "super_dev.enforcement.hook_runner" in h.get("command", "")
    ]
    assert commands
    env = {**os.environ, "MSYS2_ARG_CONV_EXCL": "*"}
    for command in commands:
        probe = "argv_stub() { printf '%s\\0' \"$@\"; }; argv_stub " + command
        proc = subprocess.run(
            [shutil.which("bash"), "--noprofile", "--norc", "-c", probe],
            cwd=tmp_path,
            env=env,
            capture_output=True,
        )
        assert proc.returncode == 0, proc.stderr
        args = proc.stdout.decode().rstrip("\0").split("\0")
        assert args[0] == executable
        assert args[args.index("--project-dir") + 1] == str(project)
