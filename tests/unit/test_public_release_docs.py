"""Verify the rendered public version documents and their current links."""

from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlsplit

import pytest
from markdown_it import MarkdownIt

from fundev.release_channel import REPOSITORY

ROOT = Path(__file__).resolve().parents[2]
PUBLIC_DOCS = ("README.md", "README_EN.md", "docs/releases/3.0.0.md")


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
    assert f"git+https://github.com/{REPOSITORY}.git@v3.0.0" in visible
    assert f"https://github.com/{REPOSITORY}/releases" in doc.links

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
