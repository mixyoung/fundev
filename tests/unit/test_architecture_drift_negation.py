"""批 D1（governance-remediation-2026-09）：架构漂移否定语境回归测试。

回归案例：架构文档写明“不采用 SQLite 状态数据库”，漂移报告曾把 SQLite 列为
Declared Tech Stack 缺失（NOT FOUND）。修复后否定命中的技术名单独呈现，不再判缺失。
"""

from pathlib import Path

from fundev.reviewers.architecture_drift import (
    DriftReport,
    _parse_architecture_doc,
)


def _write_doc(tmp_path: Path) -> Path:
    output = tmp_path / "output"
    output.mkdir(parents=True, exist_ok=True)
    doc = output / "negation-architecture.md"
    doc.write_text(
        "# 架构\n\n"
        "> 核心决定：文件型权威状态 + 统一提交入口；不采用全量事件溯源或 SQLite 状态数据库。\n\n"
        "后端采用 FastAPI 提供本地 API。\n",
        encoding="utf-8",
    )
    return doc


def test_negated_tech_is_excluded_from_declared_stack(tmp_path: Path) -> None:
    parsed = _parse_architecture_doc(_write_doc(tmp_path))

    assert any(t.lower() == "fastapi" for t in parsed["tech_stack"])
    assert all(t.lower() != "sqlite" for t in parsed["tech_stack"])
    assert any(t.lower() == "sqlite" for t in parsed["negated_tech_stack"])


def test_negated_tech_not_marked_missing_in_markdown() -> None:
    report = DriftReport(
        project_name="negation",
        declared_tech_stack=["FastAPI"],
        negated_tech_stack=["SQLite"],
        actual_tech_stack=["FastAPI"],
    )

    markdown = report.to_markdown()

    assert "SQLite **[NOT FOUND]**" not in markdown
    assert "SQLite（架构文档明确排除，不计入缺失）" in markdown


def test_affirmative_mentions_still_declared(tmp_path: Path) -> None:
    output = tmp_path / "output"
    output.mkdir(parents=True, exist_ok=True)
    doc = output / "plain-architecture.md"
    doc.write_text(
        "# 架构\n\n数据层使用 PostgreSQL；缓存使用 Redis。\n",
        encoding="utf-8",
    )

    parsed = _parse_architecture_doc(doc)

    assert any(t.lower() == "postgresql" for t in parsed["tech_stack"])
    assert any(t.lower() == "redis" for t in parsed["tech_stack"])
    assert parsed["negated_tech_stack"] == []


def test_adr_options_do_not_count_as_selected_tech(tmp_path: Path) -> None:
    doc = tmp_path / "architecture.md"
    doc.write_text(
        "# 架构\n\n"
        "不引入 CSS 框架（Tailwind 等）。\n\n"
        "| 决策 | 选项 | 结论 | 理由 |\n"
        "| --- | --- | :---: | --- |\n"
        "| 样式 | 原生 CSS 变量 / Tailwind | 原生 CSS 变量 | 零插件 |\n"
        "| 视图 | Vue / React | React | 单页 |\n",
        encoding="utf-8",
    )

    parsed = _parse_architecture_doc(doc)
    assert {tech.lower() for tech in parsed["tech_stack"]} == {"react"}
    assert {tech.lower() for tech in parsed["negated_tech_stack"]} == {"tailwind"}


def test_adr_options_do_not_hide_separate_affirmative_use(tmp_path: Path) -> None:
    doc = tmp_path / "architecture.md"
    doc.write_text(
        "# Architecture\n\n"
        "| Topic | Decision | Options | Rationale |\n"
        "| --- | --- | --- | --- |\n"
        "| Storage | PostgreSQL | PostgreSQL / SQLite | Single writer |\n\n"
        "The import tool uses SQLite for compatibility.\n\n"
        "| Module | Technology |\n"
        "| --- | --- |\n"
        "| API | FastAPI |\n",
        encoding="utf-8",
    )

    parsed = _parse_architecture_doc(doc)
    assert {tech.lower() for tech in parsed["tech_stack"]} == {"postgresql", "sqlite", "fastapi"}


def test_go_discovery_distinguishes_language_from_project_names(tmp_path: Path):
    path = tmp_path / "architecture.md"
    references = "[需求](dsh-project-governance-prd.md) Django Google demo_go"
    assert "go" not in {
        x.lower() for x in _parse_architecture_doc(path, content=references)["tech_stack"]
    }
    for example in ("后端用Go构建", "Go 1.24", "Golang", "Go1.23"):
        found = _parse_architecture_doc(path, content=example)
        assert any(x.lower().startswith("go") for x in found["tech_stack"])
    assert _parse_architecture_doc(path, content="不采用 Go")["negated_tech_stack"] == ["Go"]


def test_go_rule_does_not_reuse_pre_boundary_report(tmp_path: Path) -> None:
    import json

    from fundev.reviewers.architecture_drift import (
        inspect_architecture_drift_artifact,
        run_architecture_drift,
    )

    doc = _write_doc(tmp_path)
    doc.write_text("参见 [项目](project-governance.md)", encoding="utf-8")
    result = run_architecture_drift(tmp_path)
    assert result.evidence_identity["rule_revision"] > 3
    path = doc.parent / f"{result.project_name}-architecture-drift.json"
    old = json.loads(path.read_text(encoding="utf-8"))
    old["evidence_identity"]["rule_revision"] = 3
    old["declared_tech_stack"] = ["go"]
    path.write_text(json.dumps(old), encoding="utf-8")
    assert inspect_architecture_drift_artifact(tmp_path)["status"] == "identity_mismatch"
    assert not run_architecture_drift(tmp_path, persist=False).declared_tech_stack
    assert json.loads(path.read_bytes()) == old
