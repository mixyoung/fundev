"""Focused regressions at the data, retrieval, document and consumer boundaries."""

from __future__ import annotations

import csv
import json
from pathlib import Path

import pytest

from fundev.artifact_utils import ui_contract_filename
from fundev.creators.document_generator import DocumentGenerator
from fundev.creators.frontend_builder import FrontendScaffoldBuilder
from fundev.creators.prompt_generator import AIPromptGenerator
from fundev.design import DesignIntelligenceEngine, UIIntelligenceAdvisor
from fundev.design.charts import ChartRecommender
from fundev.design.contrast import contrast_ratio
from fundev.design.decisions import decision_conflicts
from fundev.design.landing import LandingPatternGenerator
from fundev.design.tech_stack import TechStackEngine
from fundev.design.ux_guide import UXGuideEngine
from fundev.orchestrator.knowledge import KnowledgeAugmenter, KnowledgeItem

ROOT = Path(__file__).resolve().parents[2]


def test_catalog_record_shapes_and_typed_loaders():
    engine = DesignIntelligenceEngine()
    counts = {}
    for path in engine.data_dir.glob("*.csv"):
        with path.open(encoding="utf-8", newline="") as stream:
            reader = csv.DictReader(stream, strict=True)
            rows = list(reader)
        assert rows and all(None not in row and all(row.values()) for row in rows), path
        counts[path.stem] = len(rows)
    for domain in engine.get_available_domains():
        assert "note" not in engine.search("sample", domain)
    charts = ChartRecommender().chart_types
    assert len(charts) == counts["chart_types"] == 24
    line = next(item for item in charts if item.name == "Line Chart")
    assert "Recharts" in line.best_libraries
    assert "data table" in line.accessibility_notes
    assert "categorical" in line.limitations[0]
    landing = LandingPatternGenerator().patterns
    assert len(landing) == counts["landing_patterns"]
    assert len(landing[0].sections) == 4 and "SaaS" in landing[0].best_for
    assert len(UXGuideEngine().guidelines) == counts["ux_guidelines"]
    tech = TechStackEngine()
    assert len(tech.patterns) == counts["tech_patterns"] == 13
    assert len(tech.practices) == counts["tech_practices"] == 39
    assert len(tech.performance_tips) == counts["tech_performance"] == 19
    assert (
        engine.search("玻璃拟态", "style")["results"][0]["accessibility"] == "High contrast needed"
    )
    assert engine.search("Ocean Blue", "color")["results"][0]["css_vars"].startswith("--color-")
    for domain, query in (("component", "对账"), ("layout", "画布"), ("animation", "淡入")):
        assert engine.search(query, domain)["count"] > 0


def test_bad_csv_does_not_return_a_plausible_hit(tmp_path):
    (tmp_path / "colors.csv").write_text("name,category\nOcean,blue,shifted\n", encoding="utf-8")
    with pytest.raises(ValueError, match="colors.csv"):
        DesignIntelligenceEngine(tmp_path).search("Ocean", "color")


@pytest.mark.parametrize(
    ("description", "intent"),
    [
        ("中文财务对账后台，支持查看帮助文档", "operate"),
        ("在线图片编辑器，图层、时间轴和导出", "experience"),
        ("阅读长篇文章", "read"),
        ("独立陶器品牌官网，宋体排版与自然光器物静物摄影", "persuade"),
        ("儿童机器人玩具官网，手绘插画与活力跳色", "persuade"),
    ],
)
def test_same_decision_reaches_document_theme_and_css(tmp_path, description, intent):
    generator = DocumentGenerator("demo", description)
    contract = generator.generate_ui_contract()
    assert contract == generator.generate_ui_contract()
    assert contract["surface_intent"] == intent
    assert contract["review_scope"]["platforms"] == ["web"]
    assert not decision_conflicts(contract)
    md = generator.generate_uiux()
    palette = contract["color_palette"]
    css = FrontendScaffoldBuilder(tmp_path, "demo", description)._build_css(contract)
    assert f"--primary: {palette['primary']};" in css
    assert f"--color-primary: {palette['primary']};" in md
    assert contract["typography_preset"]["heading"] in md
    assert "必须具备商业信任模块" not in md
    assert "Professional, Professional" not in md
    assert contract["design_tokens"]["css_variables"].strip().endswith("}")
    if intent == "experience":
        assert "canvas" in contract["screen_recipes"][0]["section_order"]
    if "宋体" in description:
        assert "Serif" in contract["typography_preset"]["heading"]


def test_prompt_reuses_current_contract_and_conflicts_never_overwrite_it(tmp_path):
    (tmp_path / "fundev.yaml").write_text("name: demo\nfrontend: react\n", encoding="utf-8")
    path = tmp_path / "output" / ui_contract_filename("demo")
    path.parent.mkdir(exist_ok=True)
    contract = DocumentGenerator("demo", "器物品牌官网，宋体").generate_ui_contract()
    path.write_text(json.dumps(contract), encoding="utf-8")
    assert "Noto Serif SC" in AIPromptGenerator(tmp_path, "demo").generate()
    contract["color_palette"]["primary"] = "#0000FF"
    path.write_text(json.dumps(contract), encoding="utf-8")
    before = path.read_bytes()
    with pytest.raises(ValueError, match="color-primary"):
        FrontendScaffoldBuilder(tmp_path, "demo", "")._load_ui_contract()
    with pytest.raises(ValueError, match="color-primary"):
        AIPromptGenerator(tmp_path, "demo").generate()
    assert path.read_bytes() == before
    path.write_text("{", encoding="utf-8")
    with pytest.raises(ValueError):
        FrontendScaffoldBuilder(tmp_path, "demo", "")._load_ui_contract()
    assert path.read_text(encoding="utf-8") == "{"


def test_no_compliance_by_score():
    advisor = UIIntelligenceAdvisor()
    assert contrast_ratio("rgba(0,0,0,.1)", "#fff") == pytest.approx(1.254, abs=0.002)
    assert contrast_ratio("#00000000", "#fff") == 1
    assert contrast_ratio("#000", "#ffffff80") is None
    for color, status in [
        ("#fefefe", "needs_review"),
        ("oklch(98% 0 0)", "unknown"),
        ("#000", "checked_pairs_only"),
    ]:
        css = ":root{--text:" + color + ";--bg:#fff} p{color:var(--text);background:var(--bg)}"
        result = advisor._check_accessibility_depth('<html lang="zh"><main>文字</main></html>', css)
        assert result["wcag_level"] == "unverified"
        assert result["color_contrast"]["status"] == status


def test_domain_routing_and_reference_count(tmp_path):
    directory = tmp_path / "knowledge"
    for folder in ["frontend", "design", "architecture"]:
        for source in (ROOT / "knowledge" / folder).rglob("*.md"):
            target = directory / source.relative_to(ROOT / "knowledge")
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(source.read_bytes())
    augmenter = KnowledgeAugmenter(tmp_path, web_enabled=False)
    domains = {d.name for d in (ROOT / "knowledge").iterdir() if d.is_dir()}
    assert domains <= set(augmenter._DOMAIN_STAGE_MAP)
    request = "设计一个中文财务对账后台，批量审核退款，支持查看帮助文档"
    result = augmenter.augment(request, max_local_results=3)
    assert "workspace-and-ai-interaction" in result["local_knowledge"][0]["source"]
    assert len(augmenter._tracker.references) == 3
    assert result["knowledge_application_plan"]["stage_guidance"]["uiux"]
    for name in ["api-gateway-deep-dive", "pr-checklist"]:
        item = KnowledgeItem(f"knowledge/architecture/{name}.md", name, "")
        assert augmenter._constraint_type(item) != "hard-gate"
    assert "design" not in augmenter._preferred_domains("纯后端操作，不涉及界面", "")
    assert "无障碍" in augmenter._extract_keywords("复杂操作与批量刷新页面" * 6 + "无障碍")


def test_conditional_guidance():
    ai = DocumentGenerator("demo", "AI 数据分析平台").generate_ui_contract()
    assert any("未知动作" in line for line in ai["design_guidance"])
    reading = DocumentGenerator("demo", "阅读文章").generate_ui_contract()
    assert not any("未知动作" in line for line in reading["design_guidance"])


def test_next_template_follows_declared_major_and_keeps_old_output(tmp_path):
    from fundev.creators.nextjs_scaffold import NextjsScaffoldGenerator

    generator = NextjsScaffoldGenerator.for_project(tmp_path)
    generator.generate(tmp_path, "sample")
    base = tmp_path / "output/nextjs-scaffold"
    pkg = json.loads((base / "package.json").read_text(encoding="utf-8"))
    assert pkg["dependencies"]["next"].startswith("^16.")
    assert "function proxy(" in (base / "proxy.ts").read_text(encoding="utf-8")
    assert (base / "eslint.config.mjs").is_file()
    assert pkg["scripts"]["lint"] == "eslint ."
    (tmp_path / "package.json").write_text('{"dependencies":{"next":"^14.2.0"}}', encoding="utf-8")
    older = NextjsScaffoldGenerator.for_project(tmp_path)
    assert older.next_major == 14
    with pytest.raises(ValueError, match="已有文件"):
        older.generate(tmp_path, "sample")
    assert (base / "proxy.ts").is_file()
