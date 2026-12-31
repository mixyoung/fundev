"""Run Fundev's own bounded CLI, API, browser and integration checks.

Run in a disposable checkout with development dependencies and Chromium installed.
This command does not grant workflow approvals or run any release operation.
"""

from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
import tempfile
import time
import tomllib
from pathlib import Path

from defusedxml import ElementTree

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

SUITES = {
    "cli": [
        "tests/unit/test_communication_knowledge.py::test_cli_case_json_preserves_lines_and_no_approvals",
        "tests/unit/test_quality_scope.py::test_existing_python_and_composite_project",
        "tests/unit/test_quality_scope.py::test_not_applicable_and_hints_never_award_points",
        "tests/unit/test_quality_scope.py::test_unrelated_reports_never_supply_current_score",
        "tests/unit/test_quality_scope.py::test_concise_document_and_empty_repetition",
    ],
    "api": [
        "tests/unit/test_quality_scope.py::test_console_authorization_and_project_isolation",
        "tests/unit/test_quality_scope.py::test_quality_read_only_history_and_stale",
        "tests/unit/test_quality_scope.py::test_component_report_rejects_moved_or_changed_evidence",
    ],
    "web": ["tests/integration/test_project_quality_web.py::test_workspace_quality_panel"],
    "plugins": [
        "tests/unit/test_dsh_integration.py::test_dsh_identity_and_native_skill_entry",
        "tests/unit/test_dsh_integration.py::test_dsh_real_setup_remove_preserves_other_host_and_user_bytes",
        "tests/unit/test_fundev_skill_contracts.py::test_tracked_skill_surfaces_match_the_canonical_generator",
    ],
}


def sync_documents(root: Path, write: bool = False, *, prefix: str = "fundev") -> None:
    from fundev.atomic_io import atomic_write_bytes
    from fundev.user_directories import ensure_plain_path

    version = tomllib.loads((root / "pyproject.toml").read_text(encoding="utf-8"))["project"][
        "version"
    ]
    # The project-level canonical copies and an explicitly approved change
    # are different verification targets. Never prepare or rewrite a change.
    bound_files: set[str] | None = None
    if prefix != "fundev":
        from fundev.workflow_guard import require_bound_work_item

        if write or verification_target(root, prefix) != prefix:
            raise ValueError("不能准备或覆盖已确认的专项文档")
        docs = require_bound_work_item(root, prefix, action="verify_fundev_project")
        bound_files = set(docs["artifact_binding"]["files"])
    for suffix in ("research", "prd", "architecture", "uiux"):
        source = root / "docs/product" / f"fundev-{suffix}.md"
        target = root / "output" / f"{prefix}-{suffix}.md"
        ensure_plain_path(target)
        if bound_files is not None:
            if str(target.resolve()) not in bound_files or not target.is_file():
                raise ValueError(f"当前文档未绑定到确认记录：{target.name}")
            source = target
        content = source.read_text(encoding="utf-8")
        if not content.strip():
            raise ValueError(f"空白文档：{source.name}")
        if (
            suffix in {"prd", "architecture"}
            and content.splitlines().count(f"产品版本：{version}") != 1
        ):
            raise ValueError(f"{source.name} 与项目版本不一致")
        if not target.exists() and write:
            atomic_write_bytes(target, content.encode("utf-8"))
        if not target.is_file() or target.read_text(encoding="utf-8") != content:
            raise ValueError(f"请核对 {source} 与 {target}，保留已有修改。")


def verification_target(root: Path, change_id: str = "") -> str:
    from fundev.artifact_utils import resolve_work_item_identity
    from fundev.config import ConfigManager
    from fundev.reviewers.quality_scope import quality_target
    from fundev.workflow_guard import require_bound_work_item

    config = ConfigManager(root).load()
    prefix, item, valid, pre_spec = quality_target(root, config.name)
    if not valid or pre_spec or config.name != "fundev" or item != change_id:
        raise ValueError("请明确指定当前已绑定的 Fundev 工作项，禁止覆盖其他目标。")
    if change_id:
        identity = resolve_work_item_identity(root)
        if identity.legacy or identity.binding_status != "bound" or prefix == "fundev":
            raise ValueError("工作项未正式绑定或与项目报告重名。")
        require_bound_work_item(root, change_id, action="verify_fundev_project")
    elif prefix != "fundev":
        raise ValueError("项目级验证只允许写入 Fundev 项目报告。")
    return prefix


def write_execution_report(path: Path, report: str, candidate: str) -> None:
    """Keep the human review separate from the replaceable generated summary."""
    import hashlib

    from fundev.atomic_io import atomic_write_text
    from fundev.user_directories import ensure_plain_path

    ensure_plain_path(path)
    if path.exists():
        previous = path.read_text(encoding="utf-8")
        heading = "## 宿主补充自检（交付前必做）"
        body, sep, review = previous.partition(heading)
        if (
            sep
            and f"当前代码版本 {candidate}" in body.splitlines()
            and body.strip() == report.strip()
        ):
            report = report.rstrip() + "\n\n" + sep + review
        elif previous.strip() != report.strip():
            # Archive before replacing an edited or outdated report. Keep it
            # outside the active filename search and never inherit old approval.
            digest = hashlib.sha256(previous.encode("utf-8")).hexdigest()
            archive = path.parent / "task-execution-history" / f"{path.stem}-{digest}.md"
            ensure_plain_path(archive)
            archive.parent.mkdir(parents=True, exist_ok=True)
            if not archive.exists():
                atomic_write_text(archive, previous)
            if archive.read_text(encoding="utf-8") != previous:
                raise ValueError("历史自检存档校验失败，保留当前报告")
            if sep:
                report += f"\n原有自检已存档，本轮需要重新核对。见 [历史记录]({archive.relative_to(path.parent).as_posix()})。\n"
    atomic_write_text(path, report)


def run(root: Path, change_id: str = "") -> None:
    from fundev.atomic_io import atomic_write_text
    from fundev.config import ConfigManager
    from fundev.evidence_identity import attach_evidence_identity
    from fundev.extensions.evidence import build_candidate_identity
    from fundev.orchestrator.knowledge import KnowledgeAugmenter
    from fundev.orchestrator.telemetry import PipelineTelemetryReport
    from fundev.reviewers.quality_scope import component_paths, components
    from fundev.user_directories import UserDirectoryContext, ensure_plain_path

    prefix = verification_target(root, change_id)
    sync_documents(root, prefix=prefix)
    config = ConfigManager(root).load()
    if set(components(root, config.platform)) != set(SUITES):
        raise ValueError("实际组件与本次检查范围不一致")
    output = root / "output"
    paths = component_paths(root, prefix)
    evidence = paths[0].parent
    ensure_plain_path(evidence)
    evidence.mkdir(exist_ok=True, parents=True)
    started = time.monotonic()
    telemetry = PipelineTelemetryReport(project_name=prefix)
    query = "Fundev 项目质量、可追溯测试、报告证据有效性与交付检查"
    knowledge = KnowledgeAugmenter(
        root,
        web_enabled=False,
        allowed_web_domains=config.knowledge_allowed_domains,
        cache_ttl_seconds=config.knowledge_cache_ttl_seconds,
    )
    bundle = knowledge.augment(query)
    knowledge.save_bundle(bundle, output, prefix, requirement=query)
    before = build_candidate_identity(root).candidate_digest
    suites = {}
    commands = {}
    for key, targets in SUITES.items():
        xml = evidence / f"{key}.xml"
        ensure_plain_path(xml)
        with tempfile.TemporaryDirectory(prefix=f"fundev-{key}-") as home:
            env = UserDirectoryContext.from_home(Path(home)).environment()
            env.update(
                PYTHONPATH=str(root),
                PYTHONDONTWRITEBYTECODE="1",
                FUNDEV_DISABLE_WEB="1",
                FUNDEV_QUALITY_SCREENSHOTS=str(evidence / "screens"),
                COVERAGE_FILE=str(evidence / f".coverage.{key}"),
            )
            env.pop("FUNDEV_API_KEY", None)
            env.pop("FUNDEV_API_PROJECT_ROOTS", None)
            args = [
                "-m",
                "coverage",
                "run",
                "--branch",
                "--source=fundev",
                "-m",
                "pytest",
                "-q",
                "-p",
                "no:cacheprovider",
                "--tb=short",
                *targets,
                f"--junitxml={xml.relative_to(root).as_posix()}",
            ]
            start = time.monotonic()
            commands[key] = args
            print(f"正在验证 {key}", flush=True)
            with (evidence / f"{key}.log").open("w", encoding="utf-8") as log:
                result = subprocess.run(
                    [sys.executable, *args],
                    cwd=root,
                    env=env,
                    stdout=log,
                    stderr=subprocess.STDOUT,
                    check=False,
                    timeout=600,
                )
            ok = result.returncode == 0
            if ok:
                nodes = list(ElementTree.parse(xml).iter("testcase"))
                suites[key] = [node.attrib["name"] for node in nodes]
                ok = bool(nodes) and all(
                    not any(n.tag in {"failure", "error", "skipped"} for n in node)
                    for node in nodes
                )
            telemetry.record_stage(
                key,
                key,
                ok,
                time.monotonic() - start,
                {"exit_code": result.returncode, "report": xml.name},
            )
    if verification_target(root, change_id) != prefix:
        raise RuntimeError("验证期间工作项发生变化，请重新执行")
    sync_documents(root, prefix=prefix)
    stable = build_candidate_identity(root).candidate_digest == before
    ok = stable and all(s.success for s in telemetry.stages)
    telemetry.finalize(
        ok, time.monotonic() - started, "" if ok else "有未验证项或执行期间项目发生变更"
    )
    telemetry.write(output)
    raw = {
        "target": prefix,
        "suites": suites,
        "commands": commands,
        "passed": ok,
        "kind": "component-tests",
    }
    data = attach_evidence_identity(
        raw, project_dir=root, artifact_name="component-tests", dependencies=paths[1:]
    )
    if data["evidence_identity"]["candidate_digest"] != before:
        raise RuntimeError("运行时版本已变化，请重新执行")
    atomic_write_text(paths[0], json.dumps(data, ensure_ascii=False, indent=2))
    if not ok:
        raise RuntimeError(f"组件验证未通过，详见 {evidence}")
    env = {**os.environ, "COVERAGE_FILE": str(evidence / ".coverage")}
    subprocess.run(
        [sys.executable, "-m", "coverage", "combine", "--keep", str(evidence)],
        cwd=root,
        env=env,
        check=True,
    )
    subprocess.run(
        [sys.executable, "-m", "coverage", "xml", "-o", str(evidence / "component-coverage.xml")],
        cwd=root,
        env=env,
        check=True,
    )
    lines = [
        "# Fundev 组件验证记录",
        "",
        "## 执行期验证摘要",
        "",
        f"当前代码版本 {before}",
        "仅覆盖列出的命令行、服务、控制台和插件用例。覆盖率报告反映本次抽样，不代表整个项目测试集。",
        "",
    ]
    for key, cases in suites.items():
        lines.append(f"- {key} · {len(cases)} 项 · output/quality-evidence/{prefix}/{key}.xml")
        lines.extend(f"  - {case}" for case in cases)
    lines.extend(
        ["", "## 验证边界", "", "本次只执行已列出的用例，不代替全部测试、外部宿主验收或发布审批。"]
    )
    write_execution_report(output / f"{prefix}-task-execution.md", "\n".join(lines) + "\n", before)
    print("分组件验证已完成", flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--prepare", action="store_true", help="只补充不存在的文档副本，已有差异需先核对"
    )
    parser.add_argument("--verify", action="store_true", help="执行真实组件用例并生成证据")
    parser.add_argument("--change-id", default="", help="仅验证指定且已绑定的工作项")
    options = parser.parse_args()
    if options.change_id and (options.prepare or not options.verify):
        parser.error("--change-id 仅用于 --verify，不能改写已确认的文档")
    if options.prepare or not options.verify:
        sync_documents(ROOT, options.prepare)
    if options.verify:
        run(ROOT, options.change_id)
