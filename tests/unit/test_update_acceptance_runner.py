"""Keep isolated upgrade acceptance independent of native build toolchains."""

from __future__ import annotations

import json
import subprocess
from pathlib import Path

import pytest

from super_dev.user_directories import UserDirectoryContext
from tests.support import run_update_acceptance as runner


@pytest.mark.parametrize("failed_step", [None, 1, 2])
def test_isolated_upgrade_uses_wheels_and_preserves_failures(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, failed_step: int | None
) -> None:
    # All surface snapshots and subprocesses are local fixtures in this unit test.
    monkeypatch.setattr(runner, "__file__", str(tmp_path / "tests/support/runner.py"))
    monkeypatch.setattr(
        UserDirectoryContext,
        "current",
        staticmethod(lambda: UserDirectoryContext.from_home(tmp_path / "user")),
    )
    wheel_dir = tmp_path / "wheels"
    wheel_dir.mkdir()
    wheel = wheel_dir / f"super_dev-{runner.__version__}-py3-none-any.whl"
    wheel.write_bytes(b"unit-test wheel placeholder; never installed")
    monkeypatch.setattr(runner, "_old_fixture", lambda wheel, root: root / "old.whl")
    output = tmp_path / "evidence"
    monkeypatch.setattr(
        runner.sys,
        "argv",
        ["runner", "--wheel-dir", str(wheel_dir), "--output-dir", str(output)],
    )
    calls: list[tuple[list[str], dict[str, str]]] = []

    def run(command: list[str], **kwargs: object) -> subprocess.CompletedProcess[str]:
        env = kwargs["env"]
        assert isinstance(env, dict)
        calls.append((command, dict(env)))
        code = 1 if len(calls) - 1 == failed_step else 0
        return subprocess.CompletedProcess(command, code, stdout="fixture result\n", stderr="")

    monkeypatch.setattr(runner.subprocess, "run", run)
    assert runner.main() == (0 if failed_step is None else 1)
    result = json.loads((output / "result.json").read_text(encoding="utf-8"))
    assert result["passed"] is (failed_step is None)
    assert result["surface_diff"] == {"added": [], "removed": [], "changed": []}
    assert len(calls) == (3 if failed_step is None else failed_step + 1)
    # Dependencies still resolve normally; missing/incompatible wheels must fail.
    assert all(env.get("PIP_ONLY_BINARY") == ":all:" for _, env in calls)
    assert calls[1][0][1:4] == ["-m", "pip", "install"]
    assert "--no-deps" not in calls[1][0]
    assert "--system-site-packages" not in calls[0][0]
    if failed_step is None:
        assert runner.DRIVER in calls[2][0]
        assert "-I" in calls[2][0]
        assert result["error"] == ""
    else:
        assert result["error"] == f"步骤 {failed_step} 失败，退出码 1"
        assert (output / f"step-{failed_step}.log").is_file()
