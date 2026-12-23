"""Verify the public release instructions, website catalog, and document links."""

import re
from collections import Counter
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlsplit

import pytest
from markdown_it import MarkdownIt

from fundev import __version__
from fundev.catalogs import (
    HOST_TOOL_IDS,
    PRIMARY_HOST_TOOL_IDS,
    host_display_name,
    public_host_counts,
)
from fundev.host_entry_decisions import public_host_display_order
from fundev.release_channel import REPOSITORY
from fundev.workflow_contract import (
    CANONICAL_NINE_STAGE_IDS,
    CANONICAL_STAGE_KINDS,
    STANDARD_PHASE_CHAIN,
)

ROOT = Path(__file__).resolve().parents[2]
HISTORICAL_RELEASE = "docs/releases/3.0.0.md"
SOURCE_INSTALL_DOC = "docs/INSTALL_OPTIONS.md"
PYPI_INSTALL = f'uv tool install --default-index https://pypi.org/simple "fundev=={__version__}"'
DEFAULT_INSTALL = "uv tool install fundev"
OFFLINE_INSTALL = (
    f'uv tool install --offline --no-index --find-links ./wheelhouse "fundev=={__version__}"'
)
ENTRY_DOCS = {"README.md", "README_EN.md", "docs/QUICKSTART.md", "docs/WORKFLOW_GUIDE.md"}
PUBLIC_DOCS = (
    "README.md",
    "README_EN.md",
    f"docs/releases/{__version__}.md",
    HISTORICAL_RELEASE,
)
INSTALL_DOCS = (
    "README.md",
    "README_EN.md",
    "docs/QUICKSTART.md",
    SOURCE_INSTALL_DOC,
    "docs/WORKFLOW_GUIDE.md",
    f"docs/releases/{__version__}.md",
)
CURRENT_DOCS = (
    *INSTALL_DOCS,
    "docs/FORK_UPDATES.md",
    "docs/HOST_INSTALL_SURFACES.md",
    "docs/HOST_MATRIX.md",
    "docs/HOST_USAGE_GUIDE.md",
    "docs/INTEGRATION_GUIDE.md",
    "docs/NORMALIZATION_PRINCIPLE.md",
    "docs/PRODUCT_AUDIT.md",
    "docs/PUBLISHING.md",
    "docs/README.md",
    "docs/WORKFLOW_GUIDE_EN.md",
)
INSTALL_RECIPE = re.compile(
    r"""\buv tool install[ \t]+(?=(?:--|["']?(?:fundev\b|git\+|https?://|\./)))[^`\r\n]+"""
)
PENDING_RELEASE = re.compile(r"\b3\.0\.\d+[^。\n]{0,20}(?:待发布|pending release)", re.IGNORECASE)


class _RenderedDoc(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.text: list[str] = []
        self.links: list[str] = []

    def handle_data(self, data: str) -> None:
        self.text.append(data)

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        field = "href" if tag == "a" else ("src" if tag == "img" else "")
        self.links.extend(value for key, value in attrs if key == field and value)


@pytest.mark.parametrize("document", PUBLIC_DOCS)
def test_public_version_documents_render_and_link_to_current_repository(document: str) -> None:
    path = ROOT / document
    doc = _RenderedDoc()
    doc.feed(MarkdownIt("commonmark", {"html": True}).render(path.read_text(encoding="utf-8")))
    visible = " ".join(doc.text)
    for term in ("待发布", "更名", "迁移", "pending release", "draft release notes"):
        assert term not in visible.lower()
    version = "3.0.0" if document == HISTORICAL_RELEASE else __version__
    if document == HISTORICAL_RELEASE:
        assert f"git+https://github.com/{REPOSITORY}.git@v{version}" in visible
    else:
        assert (DEFAULT_INSTALL if document in ENTRY_DOCS else PYPI_INSTALL) in visible
    release_url = f"https://github.com/{REPOSITORY}/releases"
    assert release_url in doc.links or f"{release_url}/tag/v{version}" in doc.links

    owner = REPOSITORY.partition("/")[0]
    tree_prefix = f"/{REPOSITORY}/blob/main/"
    for link in doc.links:
        url = urlsplit(link)
        if not url.scheme and not url.netloc and url.path:
            assert (path.parent / unquote(url.path)).exists(), f"{document}: {link}"
        if url.hostname == "github.com" and url.path.startswith(f"/{owner}/"):
            assert "/".join(url.path.strip("/").split("/")[:2]) == REPOSITORY
        if url.hostname == "github.com" and url.path.startswith(tree_prefix):
            assert (ROOT / unquote(url.path.removeprefix(tree_prefix))).exists(), link


def test_current_public_surfaces_follow_release_and_host_catalog() -> None:
    github_url = f"https://github.com/{REPOSITORY}"
    tag = f"v{__version__}"
    source_install = f'uv tool install --force --from "git+{github_url}.git@{tag}" fundev'
    reinstall_from_pypi = PYPI_INSTALL.replace("uv tool install ", "uv tool install --force ", 1)

    for filename in CURRENT_DOCS:
        text = (ROOT / filename).read_text(encoding="utf-8")
        assert not PENDING_RELEASE.search(text), filename
        recipes = [match.group().strip() for match in INSTALL_RECIPE.finditer(text)]
        allowed = {DEFAULT_INSTALL} if filename in ENTRY_DOCS else {PYPI_INSTALL}
        if filename in {SOURCE_INSTALL_DOC, f"docs/releases/{__version__}.md"}:
            migrate_python = reinstall_from_pypi.replace("--force ", "--force --python 3.12 ", 1)
            allowed.add(migrate_python)
            assert recipes.count(migrate_python) == 1, filename
        if filename == SOURCE_INSTALL_DOC:
            allowed.update((DEFAULT_INSTALL, reinstall_from_pypi, source_install, OFFLINE_INSTALL))
            assert recipes.count(OFFLINE_INSTALL) == 1, filename
            assert recipes.count(reinstall_from_pypi) == 1, filename
            assert recipes.count(source_install) == 1, filename
            assert recipes[0] == DEFAULT_INSTALL, filename
        assert set(recipes) <= allowed, (filename, recipes)
        if filename in ENTRY_DOCS:
            assert recipes == [DEFAULT_INSTALL], filename
        elif filename in INSTALL_DOCS:
            assert PYPI_INSTALL in recipes, filename

    installer = (ROOT / "install.sh").read_text(encoding="utf-8")
    assert f'FUNDEV_VERSION="{__version__}"' in installer.splitlines()
    sh_template = PYPI_INSTALL.replace(__version__, "${FUNDEV_VERSION}").replace('"', r"\"")
    assert f'INSTALL_COMMAND="{sh_template}"' in installer.splitlines()
    assert not PENDING_RELEASE.search(installer)

    website = ROOT / "fundev-website"
    constants = website / "lib/constants.ts"
    source = constants.read_text(encoding="utf-8")
    assert f"export const RELEASE_TAG = '{tag}';" in source
    assert "export const RELEASE_VERSION = RELEASE_TAG.slice(1);" in source
    template = DEFAULT_INSTALL
    recipes = []
    for directory in ("app", "components", "lib"):
        for path in (website / directory).rglob("*.ts*"):
            if path.suffix not in {".ts", ".tsx"}:
                continue
            recipes.extend(
                (path, match.group().strip())
                for match in INSTALL_RECIPE.finditer(path.read_text(encoding="utf-8"))
            )
    assert recipes == [(constants, template)], recipes
    sections = website / "components/sections"
    hero = (sections / "HeroSection.tsx").read_text("utf-8")
    demo = (sections / "CodeDemoSection.tsx").read_text("utf-8")
    assert 'href="#get-started"' in hero and "INSTALL_COMMAND" not in hero
    assert 'id="get-started"' in demo
    assert demo.count("command={INSTALL_COMMAND}") == 1
    assert "text: INSTALL_COMMAND" not in source

    rows = re.findall(r"\{\s*name:\s*'([^']+)',\s*category:\s*'(cli|ide|assistant)'", source)
    assert rows and rows[0][0] == "DeepSeek Harness"
    order = public_host_display_order()
    assert [name for name, _ in rows] == [
        host_display_name(target).removesuffix("（桌面版）") for target in order
    ]
    counts = public_host_counts()
    assert Counter(category for _, category in rows) == counts
    assert len(rows) == sum(counts.values())
    compatibility = (website / "components/sections/HostCompatSection.tsx").read_text(
        encoding="utf-8"
    )
    assert re.search(r"\bHOST_COUNT\s*=\s*HOSTS\.length\b", source)
    assert "${HOST_COUNT}" in compatibility
    docs = (website / "components/pages/DocsPageContent.tsx").read_text(encoding="utf-8")
    for matrix in (compatibility, docs):
        assert "HOST_INTEGRATION_LABELS[host.integration][locale]" in matrix
        assert "hostFirstPrompt(host, locale)" in matrix

        assert "host.runtime" not in matrix
        assert "适配等级" in matrix
    assert set(order) == set(HOST_TOOL_IDS)
    assert set(order) - set(PRIMARY_HOST_TOOL_IDS) == {
        "roo-code",
        "claude",
        "gemini-cli",
        "trae-solocn",
    }
    for filename, tagline, totals, matrix in (
        (
            "README.md",
            "驾驭 AI 开发，让结果如你所愿",
            r"(\d+) 个宿主",
            r"(\d+) 个 CLI、(\d+) 个 IDE 和 (\d+) 个桌面助手",
        ),
        (
            "README_EN.md",
            "Steer AI development. Build what you envisioned.",
            r"(\d+) hosts\b",
            r"(\d+) CLI hosts, (\d+) IDE hosts, and (\d+) desktop assistants",
        ),
    ):
        text = (ROOT / filename).read_text(encoding="utf-8")
        assert "AI Coding Harness" in text and tagline in text
        assert text.index("DeepSeek Harness") < text.index("Claude Code") < text.index("Codex")
        assert [int(number) for number in re.findall(totals, text)] == [len(rows)]
        groups = re.findall(matrix, text)
        assert groups and {tuple(map(int, count)) for count in groups} == {
            (counts["cli"], counts["ide"], counts["assistant"])
        }, filename


def test_installation_guides_show_current_setup_and_optional_user_sharing() -> None:
    sharing = "fundev install --with-user-skills"
    for filename in ("README.md", "README_EN.md", SOURCE_INSTALL_DOC, "docs/QUICKSTART.md"):
        guide = (ROOT / filename).read_text(encoding="utf-8")
        blocks = re.findall(r"```(?:bash|sh)\n([^`]+)\n```", guide)
        assert "fundev" in blocks and sharing in blocks, filename
        assert blocks.index("fundev") < blocks.index(sharing), filename

    for filename in (SOURCE_INSTALL_DOC, "docs/QUICKSTART.md", "docs/HOST_USAGE_GUIDE.md"):
        text = (ROOT / filename).read_text(encoding="utf-8")
        assert set(re.findall(r"\d+\.\d+\.\d+", text)) == {__version__}, filename

    site = ROOT / "fundev-website"
    assert sharing in (site / "lib/constants.ts").read_text(encoding="utf-8")
    assert "fundev install --with-user-surfaces" in (ROOT / SOURCE_INSTALL_DOC).read_text("utf-8")
    for page in ("sections/CodeDemoSection.tsx", "pages/DocsPageContent.tsx"):
        source = (site / "components" / page).read_text(encoding="utf-8")
        assert "command={USER_SETUP_COMMAND}" in source
        assert "command={USER_SKILLS_COMMAND}" in source
        assert "二选一" not in source
        for instructions in re.findall(r"installBullets: \[(.*?)\]", source, re.DOTALL):
            assert not re.search(r"\d+\.\d+\.\d+", instructions), page


def test_website_workflow_copy_follows_the_canonical_workflow() -> None:
    website = ROOT / "fundev-website"
    source = (website / "lib/workflow-copy.ts").read_text(encoding="utf-8")
    stage_list = source.split("export const WORKFLOW_STAGE_IDS = [", 1)[1].split("]", 1)[0]
    assert tuple(re.findall(r"'([a-z_]+)'", stage_list)) == CANONICAL_NINE_STAGE_IDS

    gate_expression = source.split("requiresApproval:", 1)[1].split(",", 1)[0]
    assert set(re.findall(r"id\s*===\s*'([a-z_]+)'", gate_expression)) == {
        stage for stage, kind in CANONICAL_STAGE_KINDS.items() if kind == "gate"
    }
    console = (ROOT / "fundev/web/frontend/src/workflow.ts").read_text(encoding="utf-8")
    for stage in STANDARD_PHASE_CHAIN:
        labels = re.findall(rf"^\s*{stage.key}: '([^']+)'", source, re.MULTILINE)
        assert len(labels) == 2 and labels[0] == stage.title
        assert f"['{stage.key}', '{stage.title}']" in console
        for language, filename in enumerate(("README.md", "README_EN.md")):
            assert labels[language] in (ROOT / filename).read_text(encoding="utf-8")
    assert STANDARD_PHASE_CHAIN[-1].title == "交付与发布"

    for surface in (
        "components/pages/DocsPageContent.tsx",
        "components/sections/PipelineSection.tsx",
        "components/sections/WorkflowPreview.tsx",
    ):
        assert "getWorkflowStages(locale)" in (website / surface).read_text(encoding="utf-8")


def test_internal_steps_do_not_define_another_public_pipeline() -> None:
    from fundev.branding import PHASE_NUMBERS, phase_start
    from fundev.workflow_state import PHASE_CHAIN

    assert list(PHASE_NUMBERS) == list(CANONICAL_NINE_STAGE_IDS)
    assert [item[1] for item in PHASE_CHAIN] == [stage.title for stage in STANDARD_PHASE_CHAIN]
    for phase in ("prd", "architecture", "uiux", "drafting"):
        assert "[2/9] 核心文档" in phase_start(phase)
    assert "[3/9] 核心文档确认" in phase_start("docs_confirm")
    assert "[6/9] 预览确认" in phase_start("preview_confirm")
    assert "[9/9] 交付与发布" in phase_start("deployment")
    assert "/9" not in phase_start("build_fullstack")


def test_repository_keeps_product_entry_points_and_samples_separate() -> None:
    rules = (ROOT / ".github/CODEOWNERS").read_text(encoding="utf-8").splitlines()
    assert [row.split() for row in rules if row.strip() and not row.startswith("#")] == [
        ["*", "@mixyoung"]
    ]
    assert not (ROOT / "CODEOWNERS").exists()
    assert (ROOT / "fundev/web/frontend/src/workflow.ts").is_file()
    assert (ROOT / "fundev/integrations/dsh_plugin/package.json").is_file()
    assert (ROOT / "docs/charts/images").is_dir()
    assert (ROOT / "examples/full-stack/frontend/src/App.tsx").is_file()
    assert (ROOT / "examples/full-stack/backend/src/app.js").is_file()
    assert (ROOT / "examples/full-stack/prisma/schema.prisma").is_file()
    for name in ("azure-pipelines.yml", "gitlab-ci.yml", "bitbucket-pipelines.yml", "Jenkinsfile"):
        ci = (ROOT / "deploy/ci" / name).read_text(encoding="utf-8")
        assert "examples/full-stack/frontend" in ci
        assert "examples/full-stack/backend" in ci
        assert "deploy/k8s/" in ci and "deploy/Dockerfile" in ci
    workflow = (ROOT / ".github/workflows/cd.yml").read_text(encoding="utf-8")
    assert workflow.count("kubectl apply -f deploy/k8s/") == 2


def test_brand_is_consistent_across_languages_and_installation_channels() -> None:
    website = ROOT / "fundev-website"
    constants = (website / "lib/constants.ts").read_text(encoding="utf-8")
    for filename, locale in (("README.md", "zh"), ("README_EN.md", "en")):
        document = (ROOT / filename).read_text(encoding="utf-8")
        copy = constants.split("export const PUBLIC_BRAND_COPY = {", 1)[1]
        copy = copy.split(f"  {locale}: {{", 1)[1].split("  },", 1)[0]
        parts = dict(re.findall(r"(\w+): '([^']+)'", copy))
        assert parts["lead"] + parts["emphasis"] in document
        assert "subtitle" not in parts
        hero = document.split("# " + parts["lead"] + parts["emphasis"], 1)[1]
        assert hero.lstrip().startswith("[")
        assert parts["intro"] in document
        assert "docs/CONTRIBUTION_POLICY.md" in document
    for filename in ("pyproject.toml", "npm/fundev/package.json"):
        assert "AI Coding Harness" in (ROOT / filename).read_text(encoding="utf-8")


def test_knowledge_uses_topic_headings_and_no_document_bylines() -> None:
    # Code examples may need business fields such as author and owner.
    for path in (ROOT / "knowledge").rglob("*.md"):
        text = path.read_text(encoding="utf-8-sig")
        if text.startswith("---\n"):
            header, _, text = text[4:].partition("\n---\n")
            assert not re.search(
                r"(?im)^(?:author|maintainer|owner|copyright|license):", header
            ), path
        assert not re.search(
            r"(?im)^(?:# 开发[:：].*@|> 原知识条目[:：]|\*\*维护者\*\*[:：]|#? ?©|copyright\b)",
            text,
        ), path
