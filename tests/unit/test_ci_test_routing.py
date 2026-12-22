"""Keep full-suite coverage on GitHub-hosted Linux and Windows checks selective."""

import sys
from pathlib import Path
from types import SimpleNamespace

import pytest
import yaml

from scripts import check_cloud_tests as cloud
from tests import conftest
from tests.support import run_safe_baseline as baseline

ROOT = Path(__file__).resolve().parents[2]
COMMIT = "a" * 40


def test_full_suite_runs_on_standard_ubuntu_and_windows_keeps_compatibility_checks():
    workflow = yaml.safe_load((ROOT / ".github/workflows/ci.yml").read_text(encoding="utf-8"))
    jobs = workflow["jobs"]
    linux = jobs["quality"]
    matrix = linux["strategy"]["matrix"]
    assert matrix["os"] == ["ubuntu-24.04"]
    assert linux["runs-on"] == "${{ matrix.os }}"
    expected = ("3.11", "3.12", "3.13", "3.14", "3.15")
    assert tuple(matrix["python-version"]) == cloud.VERSIONS == expected
    assert linux["name"] == "Quality (Python ${{ matrix.python-version }})"
    core = jobs["core-verification"]["strategy"]["matrix"]
    assert core["os"] == ["windows-latest"]
    assert tuple(core["python-version"]) == expected
    assert {"os": "ubuntu-latest", "python-version": "3.13"} in core["include"]
    step = next(s for s in linux["steps"] if s.get("name") == "Run full test suite on Ubuntu")
    assert step["run"] == "pytest tests/ -q --timeout=120"
    assert not step.get("continue-on-error") and "if" not in step

    windows = jobs["windows-baseline"]
    assert windows["runs-on"] == "windows-latest"
    assert windows["name"] == "Windows baseline evidence (Python ${{ matrix.python-version }})"
    assert windows["strategy"]["matrix"]["python-version"] == matrix["python-version"]
    assert not windows.get("continue-on-error") and not linux.get("continue-on-error")
    focused = next(s for s in windows["steps"] if s.get("name") == "Verify Windows compatibility")
    assert not focused.get("continue-on-error") and "if" not in focused
    commands = [s["run"] for s in windows["steps"] if "run" in s]
    checks = [line for line in commands if "run_safe_baseline" in line]
    assert checks == [focused["run"]]
    assert checks[0].split()[3] == "windows-focused"
    assert "--fail-on-test-failure" in checks[0]
    assert not any("pytest" in line for line in commands)
    stages = baseline.MODE_EXECUTION_PLAN["windows-focused"]
    assert stages == ("isolation-smoke", "user-surfaces", "windows-focused")
    files = [f for stage in stages for f in baseline.MODE_SELECTORS[stage]]
    assert len(files) == len(set(files))
    assert all((ROOT / f).is_file() for f in files)
    for name in ("dsh_integration", "dsh_plugin_snapshot", "native_host_guard", "source_inventory"):
        assert f"tests/unit/test_{name}.py" in files


@pytest.mark.parametrize("mode", ["unit", "repeatability"])
def test_windows_rejects_full_baselines_before_starting_tests(tmp_path, monkeypatch, mode):
    monkeypatch.setattr(sys, "platform", "win32")
    output = tmp_path / "unused"
    result = baseline.run_baseline(
        mode=mode, output_dir=output, timeout_seconds=10, fail_on_test_failure=True
    )
    assert result == 2
    assert not output.exists()


def test_windows_direct_pytest_guard_preserves_targeted_and_collect_only(monkeypatch):
    monkeypatch.setattr(conftest, "os", SimpleNamespace(name="nt"))
    options = SimpleNamespace(collectonly=False)
    session = SimpleNamespace(
        config=SimpleNamespace(option=options), items=[SimpleNamespace(path=Path(__file__))]
    )
    conftest.pytest_collection_finish(session)
    session.items = [SimpleNamespace(path=p) for p in (ROOT / "tests/unit").rglob("test_*.py")]
    with pytest.raises(pytest.UsageError, match="Ubuntu"):
        conftest.pytest_collection_finish(session)
    options.collectonly = True
    conftest.pytest_collection_finish(session)


@pytest.fixture
def evidence(monkeypatch):
    run = {
        "head_sha": COMMIT,
        "event": "push",
        "head_repository": {"full_name": cloud.REPO},
        "path": ".github/workflows/ci.yml",
        "status": "completed",
        "conclusion": "success",
        "id": 123,
        "html_url": "https://example.org/ci",
    }
    jobs = [
        {
            "name": f"{title} (Python {version})",
            "head_sha": COMMIT,
            "conclusion": "success",
            "labels": [runner],
            "html_url": "https://example.org/job",
            "steps": [{"name": step_name, "conclusion": "success"}],
        }
        for title, runner, step_name in (
            ("Quality", "ubuntu-24.04", "Run full test suite on Ubuntu"),
            ("Windows baseline evidence", "windows-latest", "Verify Windows compatibility"),
        )
        for version in cloud.VERSIONS
    ]
    replies = {
        f"actions/workflows/ci.yml/runs?head_sha={COMMIT}": {"workflow_runs": [run]},
        "actions/runs/123/jobs?per_page=100": {"jobs": jobs},
    }
    monkeypatch.setattr(cloud, "_api", replies.__getitem__)
    monkeypatch.setattr(cloud, "_read", lambda *args: COMMIT if "rev-parse" in args else "")
    return run, jobs


@pytest.mark.parametrize("index", range(2 * len(cloud.VERSIONS)))
def test_windows_preflight_requires_each_platform_version_pair(evidence, index):
    cloud.check_cloud_tests()
    missing = evidence[1].pop(index)
    with pytest.raises(ValueError) as exc:
        cloud.check_cloud_tests()
    assert missing["name"] in str(exc.value)


@pytest.mark.parametrize("case", ["sha", "event", "workflow", "job", "step", "runner", "dirty"])
def test_windows_preflight_does_not_misreport_incomplete_evidence(evidence, monkeypatch, case):
    run, jobs = evidence
    if case == "sha":
        run["head_sha"] = "b" * 40
    elif case == "event":
        run["event"] = "pull_request"
    elif case == "workflow":
        run["conclusion"] = "failure"
    elif case == "job":
        jobs[0]["conclusion"] = "cancelled"
    elif case == "step":
        jobs[0]["steps"][0]["conclusion"] = "skipped"
    elif case == "runner":
        jobs[0]["labels"] = ["windows-latest"]
    else:
        monkeypatch.setattr(cloud, "_read", lambda *args: "dirty")
    with pytest.raises(ValueError):
        cloud.check_cloud_tests()
