"""Read CI evidence for a clean Fundev checkout without dispatching a workflow."""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
REPO = "mixyoung/fundev"
VERSIONS = ("3.11", "3.12", "3.13", "3.14", "3.15")
CHECKS = (
    ("Quality", "ubuntu-24.04", "Run full test suite on Ubuntu"),
    ("Windows baseline evidence", "windows-latest", "Verify Windows compatibility"),
)


def _read(*args: str) -> str:
    return subprocess.run(
        args, cwd=ROOT, check=True, stdout=subprocess.PIPE, encoding="utf-8", timeout=45
    ).stdout.strip()


def _api(endpoint: str) -> dict[str, Any]:
    data = json.loads(_read("gh", "api", "--hostname", "github.com", f"repos/{REPO}/{endpoint}"))
    if not isinstance(data, dict):
        raise ValueError("GitHub 返回的工作流数据格式无效。")
    return data


def check_cloud_tests() -> None:
    commit = _read("git", "rev-parse", "HEAD")
    if _read("git", "status", "--porcelain"):
        raise ValueError("工作区有本地改动，云端结果无法覆盖这些改动。")

    runs = _api(f"actions/workflows/ci.yml/runs?head_sha={commit}")["workflow_runs"]
    run = next(
        (
            item
            for item in runs
            if item["head_sha"] == commit
            and item["event"] in {"push", "workflow_dispatch"}
            and item["head_repository"]["full_name"] == REPO
            and item["path"] == ".github/workflows/ci.yml"
        ),
        None,
    )
    if not run:
        raise ValueError(f"没有对应 {commit} 的 CI 结果。请查看 GitHub Actions 的 CI 工作流。")
    print(f"{commit}  {run['html_url']}")
    if run["status"] != "completed" or run["conclusion"] != "success":
        raise ValueError(f"该提交的 CI 尚未通过（{run['status']} / {run['conclusion']}）。")

    jobs = _api(f"actions/runs/{run['id']}/jobs?per_page=100")["jobs"]
    for title, runner, step_name in CHECKS:
        for version in VERSIONS:
            name = f"{title} (Python {version})"
            job = next((j for j in jobs if j["name"] == name), None)
            if (
                job is None
                or job["head_sha"] != commit
                or job["conclusion"] != "success"
                or job["labels"] != [runner]
                or not any(
                    step["name"] == step_name and step["conclusion"] == "success"
                    for step in job["steps"]
                )
            ):
                raise ValueError(f"{name} 缺少同一提交的测试通过记录（{step_name}）。")
            print(f"{name}  {job['html_url']}")
    if _read("git", "rev-parse", "HEAD") != commit or _read("git", "status", "--porcelain"):
        raise ValueError("核对期间工作区发生变化。")


if __name__ == "__main__":
    try:
        check_cloud_tests()
    except (OSError, subprocess.SubprocessError, ValueError, KeyError, TypeError) as exc:
        print(f"无法核验 GitHub Actions 测试结果。{exc}", file=sys.stderr)
        sys.exit(1)
