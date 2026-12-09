#!/usr/bin/env python3
"""Run release-blocking mypy checks on the supported core surface."""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
from pathlib import Path

CORE_TYPE_TARGETS = [
    "fundev/analyzer/baseline_audit.py",
    "fundev/baseline_governance.py",
    "fundev/cli_deploy_runtime_mixin.py",
    "fundev/evidence_identity.py",
    "fundev/framework_harness.py",
    "fundev/host_adapters.py",
    "fundev/host_diagnostics.py",
    "fundev/host_entry_decisions.py",
    "fundev/host_registry.py",
    "fundev/host_runtime_governance.py",
    "fundev/host_runtime_probe.py",
    "fundev/host_runtime_validation.py",
    "fundev/host_session_resume.py",
    "fundev/host_usage_profile.py",
    "fundev/host_workflow_context.py",
    "fundev/integrations/manager.py",
    "fundev/review_state.py",
    "fundev/web/api.py",
    "fundev/work_mode.py",
    "fundev/workflow_guard.py",
    "fundev/workflow_stage_truth.py",
    "fundev/workflow_state.py",
]


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Run release-blocking mypy checks on the supported core surface."
    )
    parser.add_argument(
        "--project-dir",
        default=".",
        help="Project root directory. Defaults to current directory.",
    )
    parser.add_argument(
        "--json",
        action="store_true",
        help="Emit a JSON summary instead of plain text.",
    )
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    project_dir = Path(args.project_dir).resolve()

    cmd = [sys.executable, "-m", "mypy", *CORE_TYPE_TARGETS]
    result = subprocess.run(
        cmd,
        cwd=project_dir,
        capture_output=True,
        text=True,
    )

    payload = {
        "project_dir": str(project_dir),
        "targets": CORE_TYPE_TARGETS,
        "command": cmd,
        "status": "pass" if result.returncode == 0 else "fail",
        "stdout": result.stdout.strip(),
        "stderr": result.stderr.strip(),
    }

    if args.json:
        print(json.dumps(payload, ensure_ascii=False, indent=2))
    else:
        print(
            f"[{'PASS' if result.returncode == 0 else 'FAIL'}] type-gates "
            f"({len(CORE_TYPE_TARGETS)} targets)"
        )
        if result.stdout.strip():
            print(result.stdout.strip())
        if result.stderr.strip():
            print(result.stderr.strip(), file=sys.stderr)

    return result.returncode


if __name__ == "__main__":
    raise SystemExit(main())
