"""Do not let a recognized Vitest verification rewrite project input caches."""

import json

import pytest

from super_dev.reviewers.quality_gate import CheckStatus, QualityGateChecker


@pytest.mark.parametrize(
    "script,version,expect_flag",
    [
        ("vitest run", "3.2.7", True),
        ("vitest run --reporter=dot", "3.2.7", True),
        ("vitest run", "4.0.0", False),
        ("vitest run", None, False),
        ("node tools/test.js", "3.2.7", False),
        ("vitest run && node tools/after.js", "3.2.7", False),
        ("vitest run --cache", "3.2.7", False),
    ],
)
def test_quality_preserves_test_command_but_disables_supported_vitest_cache(
    tmp_path, monkeypatch, script, version, expect_flag
):
    (tmp_path / "super-dev.yaml").write_text(
        "name: fixture\nplatform: web\nfrontend: react\nbackend: none\n", encoding="utf-8"
    )
    target = tmp_path / "frontend"
    target.mkdir()
    (target / "package.json").write_text(
        json.dumps({"scripts": {"test": script}}), encoding="utf-8"
    )
    if version:
        package = target / "node_modules/vitest/package.json"
        package.parent.mkdir(parents=True)
        package.write_text(json.dumps({"name": "vitest", "version": version}), encoding="utf-8")
    checker = QualityGateChecker(tmp_path, "fixture", {"frontend": "react", "platform": "web"})
    monkeypatch.setattr(
        "super_dev.reviewers.quality_gate_evidence_mixin.shutil.which",
        lambda name: "/fake/npm" if name == "npm" else None,
    )
    calls = []

    def execute(cmd, timeout=120):
        calls.append((cmd, timeout))
        return {"returncode": 0, "stdout": "23 passed", "stderr": "", "timed_out": False}

    monkeypatch.setattr(checker, "_run_command", execute)
    config_before = (target / "package.json").read_bytes()
    checks = checker._check_testing()
    assert len(calls) == 1
    base = ["/fake/npm", "--prefix", str(target), "run", "test", "--if-present"]
    assert calls[0] == (base + (["--", "--no-cache"] if expect_flag else []), 240)
    assert any(c.name == "测试执行" and c.status is CheckStatus.PASSED for c in checks)
    assert (target / "package.json").read_bytes() == config_before


@pytest.mark.parametrize(
    "timed_out,expected", [(False, CheckStatus.FAILED), (True, CheckStatus.WARNING)]
)
def test_cache_control_does_not_turn_test_failure_or_timeout_into_success(
    tmp_path, monkeypatch, timed_out, expected
):
    (tmp_path / "super-dev.yaml").write_text(
        "name: fixture\nplatform: web\nfrontend: react\nbackend: none\n", encoding="utf-8"
    )
    target = tmp_path / "frontend"
    target.mkdir()
    (target / "package.json").write_text('{"scripts":{"test":"vitest run"}}', encoding="utf-8")
    package = target / "node_modules/vitest/package.json"
    package.parent.mkdir(parents=True)
    package.write_text('{"name":"vitest","version":"3.2.7"}', encoding="utf-8")
    checker = QualityGateChecker(tmp_path, "fixture", {"frontend": "react", "platform": "web"})
    monkeypatch.setattr(
        "super_dev.reviewers.quality_gate_evidence_mixin.shutil.which",
        lambda name: "/fake/npm" if name == "npm" else None,
    )
    monkeypatch.setattr(
        checker,
        "_run_command",
        lambda cmd, timeout=120: {
            "returncode": 1,
            "stdout": "actual failure",
            "stderr": "",
            "timed_out": timed_out,
        },
    )
    checks = checker._check_testing()
    execution = next(c for c in checks if c.name == "测试执行")
    assert execution.status is expected
    assert execution.status is not CheckStatus.PASSED
