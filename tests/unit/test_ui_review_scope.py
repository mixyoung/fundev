"""UI checks must follow explicitly declared surfaces/platforms, not page count."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from super_dev.evidence_contract import EvidenceStatus
from super_dev.reviewers.ui_review import UIReviewReviewer
from super_dev.reviewers.ui_review_scope import resolve_ui_review_scope


def project(
    root: Path,
    *,
    intent: str = "operate",
    platforms=None,
    pages: int = 1,
    platform: str = "web",
    scoped: bool = True,
) -> UIReviewReviewer:
    (root / "super-dev.yaml").write_text(
        f"name: scoped-ui\ndescription: task workspace\nplatform: {platform}\nfrontend: react\nbackend: none\n",
        encoding="utf-8",
    )
    output = root / "output"
    output.mkdir()
    (output / "scoped-ui-uiux.md").write_text(
        "# Interface\n\n## 设计原则\n任务操作优先，不是营销页面。\n"
        "## 组件生态与实现基线\nReact及原生CSS。\n## 布局\n每个页面有页头和操作区。\n"
        "## 图标规格\nLucide。\n## 字体\n自定义系统字体栈。\n## 颜色\n语义色。\n"
        "## 设计变量\n共享Token。\n## 备选实现路径\n不引入未确认组件生态。\n"
        "## 屏幕配方\n各页面独立声明。\n## 验收自检\nWeb浏览器、键盘、异常、真实图片。\n",
        encoding="utf-8",
    )
    contract = {
        "surface_intent": intent,
        "screen_recipes": [
            {
                "id": f"page-{i}",
                "label": f"Page {i}",
                "route": "/" if i == 0 else f"/page-{i}",
                "section_order": ["header", "main"],
                "required_states": ["empty", "error"],
            }
            for i in range(pages)
        ],
    }
    if scoped:
        contract["review_scope"] = {
            "version": 1,
            "platforms": platforms if platforms is not None else [platform],
            "rationale": "使用已确认的产品表面与目标端；不以页面数量分类。",
        }
    (output / "scoped-ui-ui-contract.json").write_text(
        json.dumps(contract, ensure_ascii=False), encoding="utf-8"
    )
    frontend = root / "frontend"
    frontend.mkdir()
    (frontend / "index.html").write_text(
        '<html><body><div id="root"></div><script type="module" src="./src/main.tsx"></script></body></html>',
        encoding="utf-8",
    )
    source = frontend / "src"
    source.mkdir()
    (source / "main.tsx").write_text(
        'import "./tokens.css"; export function App(){return <header><main>Page 0 filter empty error</main></header>}',
        encoding="utf-8",
    )
    (source / "tokens.css").write_text(
        ':root { --color-text: #123456; --font-sans: "Segoe UI"; } body { color: var(--color-text); font-family: var(--font-sans); }',
        encoding="utf-8",
    )
    return UIReviewReviewer(root, "scoped-ui", {"frontend": "react", "platform": platform})


@pytest.mark.parametrize("pages", [1, 3])
@pytest.mark.parametrize("intent", ["operate", "read", "experience"])
def test_non_marketing_scope_does_not_require_hero_or_five_platforms(tmp_path, pages, intent):
    report = project(tmp_path, intent=intent, pages=pages).review()
    proof = report.alignment_summary["proof_composition_rules"]
    assert proof["applicable"] is False and proof["passed"] is None
    assert proof["reason"]
    assert report.alignment_summary["platform_scope"]["passed"] is True
    assert not any(
        "五端口径" in finding.title or "证明构图规则" in finding.title
        for finding in report.findings
    )
    # Scope never blesses incomplete universal design inputs or replaces image evidence.
    assert report.source_status is EvidenceStatus.FAIL
    assert report.to_dict()["results"]["frontend-runtime"]["status"] == "BLOCKED"
    assert report.to_dict()["results"]["ui-visual-review"]["status"] == "BLOCKED"


@pytest.mark.parametrize("scoped", [False, True])
def test_marketing_surfaces_keep_proof_requirements(tmp_path, scoped):
    report = project(tmp_path, intent="persuade", scoped=scoped, pages=2).review()
    assert report.alignment_summary["proof_composition_rules"]["passed"] is False
    assert any("证明构图规则" in finding.title for finding in report.findings)


@pytest.mark.parametrize("platforms", [["web", "desktop"], ["mobile", "web"]])
def test_additional_declared_platform_cannot_be_silently_omitted(tmp_path, platforms):
    reviewer = project(tmp_path, platforms=platforms, pages=3)
    report = reviewer.review()
    assert report.alignment_summary["platform_scope"]["passed"] is False
    assert report.source_status is EvidenceStatus.FAIL


@pytest.mark.parametrize("platforms", [[], ["unknown"], ["desktop"], "web"])
def test_invalid_or_config_conflicting_scope_fails_closed(tmp_path, platforms):
    report = project(tmp_path, platforms=platforms).review()
    assert report.alignment_summary["review_scope"]["passed"] is False
    assert report.source_status is EvidenceStatus.FAIL


@pytest.mark.parametrize("wired", [True, False, "comment", "tests-only"])
def test_equivalent_css_theme_requires_a_real_reachable_import(tmp_path, wired):
    reviewer = project(tmp_path)
    main = tmp_path / "frontend/src/main.tsx"
    if wired is False:
        main.write_text(
            "export function App(){return <header><main>filter</main></header>}", encoding="utf-8"
        )
    elif wired == "comment":
        main.write_text(
            '// import "./tokens.css";\nexport function App(){return <header><main>filter</main></header>}',
            encoding="utf-8",
        )
    elif wired == "tests-only":
        main.write_text(
            "export function App(){return <header><main>filter</main></header>}", encoding="utf-8"
        )
        tests = tmp_path / "frontend/tests"
        tests.mkdir()
        (tests / "theme.test.ts").write_text('import "../src/tokens.css";', encoding="utf-8")
    report = reviewer.review()
    assert report.alignment_summary["theme_entry"]["passed"] is (wired is True)


def test_operate_label_does_not_waive_observed_marketing_bloat(tmp_path):
    reviewer = project(tmp_path)
    main = tmp_path / "frontend/src/main.tsx"
    main.write_text(
        "export function App(){return <main>hero testimonial pricing</main>}", encoding="utf-8"
    )
    report = reviewer.review()
    assert report.alignment_summary["surface_intent"]["passed"] is False
    assert report.source_status is EvidenceStatus.FAIL


@pytest.mark.parametrize("field", ["design_context_protocol", "tweak_strategy"])
def test_absent_optional_protocol_is_not_a_pass_and_explicit_empty_still_fails(tmp_path, field):
    reviewer = project(tmp_path)
    first = reviewer.review()
    assert first.alignment_summary[field]["applicable"] is False
    assert first.alignment_summary[field]["passed"] is None
    file = tmp_path / "output/scoped-ui-ui-contract.json"
    contract = json.loads(file.read_text(encoding="utf-8"))
    contract[field] = {}
    file.write_text(json.dumps(contract, ensure_ascii=False), encoding="utf-8")
    second = reviewer.review()
    assert second.alignment_summary[field]["applicable"] is True
    assert second.alignment_summary[field]["passed"] is False
    assert second.source_status is EvidenceStatus.FAIL


def test_scoped_contract_does_not_waive_functional_emoji(tmp_path):
    reviewer = project(tmp_path, pages=3)
    source = tmp_path / "frontend/src/main.tsx"
    source.write_text(
        'import "./tokens.css"; export function App(){return <header><button>🚀 Launch</button></header>}',
        encoding="utf-8",
    )
    report = reviewer.review()
    assert any(f.level == "critical" and "emoji" in f.title for f in report.findings)
    assert report.alignment_summary["banned_patterns"]["passed"] is False
    assert report.source_status is EvidenceStatus.FAIL


def test_theme_import_graph_supports_multiple_entries_without_blessing_unwired_page(tmp_path):
    reviewer = project(tmp_path, pages=3)
    source = tmp_path / "frontend/src"
    (source / "details.tsx").write_text(
        'import "./tokens.css"; export const page="details";', encoding="utf-8"
    )
    second = tmp_path / "frontend/details.html"
    second.write_text(
        '<html><script type="module" src="./src/details.tsx"></script></html>', encoding="utf-8"
    )
    assert reviewer.review().alignment_summary["theme_entry"]["passed"] is True
    (source / "details.tsx").write_text('export const page="details";', encoding="utf-8")
    assert reviewer.review().alignment_summary["theme_entry"]["passed"] is False


@pytest.mark.parametrize(
    "platform,document",
    [("web", "Web浏览器"), ("mobile", "H5应用"), ("wechat", "微信小程序"), ("desktop", "桌面应用")],
)
def test_scope_recognizes_existing_ui_platforms_without_imposing_other_targets(platform, document):
    scope = resolve_ui_review_scope(
        {
            "surface_intent": "operate",
            "review_scope": {
                "version": 1,
                "platforms": [platform],
                "rationale": "明确的当前产品目标。",
            },
        },
        {"platform": platform},
    )
    assert scope is not None
    assert scope.missing_platforms(document) == []
    assert scope.platforms == (platform,)


@pytest.mark.parametrize(
    "attributes,applied",
    [
        ('rel="stylesheet"', True),
        ('rel="preload" as="style"', False),
        ('rel="stylesheet" disabled', False),
        ('rel="alternate stylesheet"', False),
        ('rel="stylesheet" media="print"', False),
        ('rel="stylesheet" media="screen"', True),
    ],
)
def test_html_theme_links_must_apply_the_style(tmp_path, attributes, applied):
    reviewer = project(tmp_path)
    (tmp_path / "frontend/src/main.tsx").write_text(
        'export const content="page";', encoding="utf-8"
    )
    (tmp_path / "frontend/index.html").write_text(
        f'<html><link {attributes} href="./src/tokens.css">'
        '<script type="module" src="./src/main.tsx"></script></html>',
        encoding="utf-8",
    )
    assert reviewer.review().alignment_summary["theme_entry"]["passed"] is applied


@pytest.mark.parametrize("media,applied", [("", True), ("print", False)])
def test_leading_css_imports_preserve_application_conditions(tmp_path, media, applied):
    reviewer = project(tmp_path)
    (tmp_path / "frontend/src/main.tsx").write_text(
        '"use client"; import "./entry.css"; export const page="ready";', encoding="utf-8"
    )
    (tmp_path / "frontend/src/entry.css").write_text(
        f'@import "./palette.css" {media}; body {{ color: var(--color-text); }}', encoding="utf-8"
    )
    (tmp_path / "frontend/src/palette.css").write_text(
        ":root { --color-text: #123456; }", encoding="utf-8"
    )
    assert reviewer.review().alignment_summary["theme_entry"]["passed"] is applied


@pytest.mark.parametrize("media,applied", [("print", False), ("screen", True)])
def test_theme_tokens_preserve_enclosing_media_conditions(tmp_path, media, applied):
    reviewer = project(tmp_path)
    (tmp_path / "frontend/src/tokens.css").write_text(
        f"@media {media} {{ :root {{ --color-text: #123456; }} "
        "body { color: var(--color-text); } }",
        encoding="utf-8",
    )
    assert reviewer.review().alignment_summary["theme_entry"]["passed"] is applied


@pytest.mark.parametrize("case", ["template-import", "preload-only", "non-global-variable"])
def test_theme_capability_rejects_unapplied_or_non_global_styles(tmp_path, case):
    reviewer = project(tmp_path)
    source = tmp_path / "frontend/src/main.tsx"
    css = tmp_path / "frontend/src/tokens.css"
    if case == "template-import":
        source.write_text(
            'const example = `\nimport "./tokens.css";\n`;\nexport function App(){return <main>Content</main>}',
            encoding="utf-8",
        )
    elif case == "preload-only":
        source.write_text("export function App(){return <main>Content</main>}", encoding="utf-8")
        (tmp_path / "frontend/index.html").write_text(
            '<html><link rel="preload" as="style" href="./src/tokens.css">'
            '<script type="module" src="./src/main.tsx"></script></html>',
            encoding="utf-8",
        )
    else:
        css.write_text(
            ":root { color-scheme: light; } .preview { --color-text: #123456; } "
            "body { color: var(--color-text); }",
            encoding="utf-8",
        )
    assert reviewer.review().alignment_summary["theme_entry"]["passed"] is False
