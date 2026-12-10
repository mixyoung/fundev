"""Bounded source-review applicability and equivalent, reachable CSS theme wiring.

This is a projection of project/contract inputs, not workflow state or approval.
An absent scope retains legacy checks; an invalid explicit scope is an error.
"""

from __future__ import annotations

import re
from collections.abc import Mapping
from dataclasses import dataclass
from html.parser import HTMLParser
from pathlib import Path
from typing import Any

_INTENTS = {"operate", "persuade", "read", "experience"}
_PLATFORM_PATTERNS = {
    "web": r"(?i:web|h5|browser)|网页|浏览器",
    "mobile": r"(?i:mobile|h5|\bapp\b)|移动端|移动应用",
    "wechat": r"(?i:wechat|miniapp|mini-program)|微信小程序|小程序",
    "desktop": r"(?i:desktop)|桌面端|桌面应用",
}


@dataclass(frozen=True)
class UIReviewScope:
    surface_intent: str
    platforms: tuple[str, ...]
    rationale: str

    @property
    def marketing(self) -> bool:
        return self.surface_intent == "persuade"

    def missing_platforms(self, document: str) -> list[str]:
        return [p for p in self.platforms if re.search(_PLATFORM_PATTERNS[p], document) is None]


def resolve_ui_review_scope(
    contract: Mapping[str, Any], config: Mapping[str, Any]
) -> UIReviewScope | None:
    if "review_scope" not in contract:
        return None
    raw = contract["review_scope"]
    if not isinstance(raw, dict) or type(raw.get("version")) is not int or raw["version"] != 1:
        raise ValueError("显式UI评审范围缺少有效版本。")
    intent = contract.get("surface_intent")
    platforms = raw.get("platforms")
    rationale = raw.get("rationale")
    if (
        not isinstance(intent, str)
        or intent not in _INTENTS
        or not isinstance(platforms, list)
        or not 0 < len(platforms) <= len(_PLATFORM_PATTERNS)
        or any(not isinstance(p, str) or p not in _PLATFORM_PATTERNS for p in platforms)
        or len(set(platforms)) != len(platforms)
        or not isinstance(rationale, str)
        or not rationale.strip()
    ):
        raise ValueError("显式UI评审范围的表面意图、目标端或适用理由不完整。")
    platform = config.get("platform")
    if not isinstance(platform, str) or platform not in platforms:
        raise ValueError("UI评审范围没有覆盖项目配置的目标端，不能缩小检查。")
    return UIReviewScope(intent, tuple(platforms), rationale.strip())


_COMMENT_OR_STRING = re.compile(
    r"""("(?:\\.|[^"\\])*"|'(?:\\.|[^'\\])*'|`(?:\\.|[^`\\])*`)|/\*.*?\*/|//[^\n]*|<!--.*?-->""",
    re.DOTALL,
)
_STATIC_IMPORT = re.compile(
    r"""(?:import\s+(?:(?:type\s+)?(?:[\w$]+\s*(?:,\s*)?)?(?:\{[^{}]*\}|\*\s+as\s+[\w$]+)?\s+from\s+)?|export\s+(?:\{[^{}]*\}|\*(?:\s+as\s+[\w$]+)?)\s+from\s+)['"](?P<module>[^'"\n]+)['"][ \t]*(?:;|(?=\n|$))""",
    re.DOTALL,
)
_CSS_IMPORT = re.compile(
    r"""@import\s+(?:url\(\s*)?['"](?P<module>[^'"]+)['"]\s*\)?\s*(?P<media>[^;{}]*);""",
    re.I,
)
_EXTENSIONS = (".ts", ".tsx", ".js", ".jsx", ".css", ".scss", ".less", ".mjs", ".vue", ".svelte")


def _leading_imports(content: str, *, css: bool = False) -> list[str]:
    # Deliberately conservative: accept a leading static import block, not import
    # text buried in executable code, JSX, strings or templates. Unknown/dynamic
    # syntax supplies no proof. Do not execute or expand it to guess reachability.
    remaining = content.removeprefix(chr(0xFEFF)).lstrip()
    imports = []
    while remaining:
        directive = re.match(
            r"""(?:['"](?:use client|use strict|use server)['"]\s*;?|@(?:charset|layer)\s+[^;{}]+;)\s*""",
            remaining,
        )
        if directive:
            remaining = remaining[directive.end() :].lstrip()
            continue
        match = (_CSS_IMPORT if css else _STATIC_IMPORT).match(remaining)
        if not match:
            break
        text = match.group(0)
        if css:
            accepted = match.group("media").strip().lower() in {"", "screen", "all"}
        else:
            accepted = not re.match(r"(?:import|export)\s+type\b", text)
        if accepted:
            imports.append(match.group("module"))
        remaining = remaining[match.end() :].lstrip()
    return imports


class _AppliedHTMLAssets(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.imports: list[str] = []
        self._inert_depth = 0

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        if tag in {"template", "noscript"}:
            self._inert_depth += 1
            return
        if self._inert_depth:
            return
        attributes = dict(attrs)
        if tag == "script" and "nomodule" not in attributes:
            if attributes.get("type", "") not in {
                "",
                "module",
                "text/javascript",
                "application/javascript",
            }:
                return
            source = attributes.get("src")
            if source:
                self.imports.append(source)
        elif tag == "link":
            rel = set((attributes.get("rel") or "").lower().split())
            if (
                "stylesheet" in rel
                and "alternate" not in rel
                and "disabled" not in attributes
                and (attributes.get("media") or "all").lower() in {"all", "screen"}
            ):
                target = attributes.get("href")
                if target:
                    self.imports.append(target)

    def handle_endtag(self, tag: str) -> None:
        if tag in {"template", "noscript"} and self._inert_depth:
            self._inert_depth -= 1


def _media_applies(condition: str) -> bool:
    for query in condition.lower().split(","):
        query = query.strip()
        if not query:
            continue
        if re.match(r"(?:only\s+)?(?:print|speech)\b", query):
            continue
        if re.match(r"not\s+(?:screen|all)\b", query):
            continue
        return True
    return False


def _without_inapplicable_media(css: str) -> str:
    match = re.search(r"@media\s+([^{};]+)\{", css, re.IGNORECASE)
    if match is None:
        return css
    depth = 1
    close = -1
    for index in range(match.end(), len(css)):
        if css[index] == "{":
            depth += 1
        elif css[index] == "}":
            depth -= 1
            if depth == 0:
                close = index
                break
    if close < 0:
        return css
    body = css[match.end() : close]
    retained = _without_inapplicable_media(body) if _media_applies(match.group(1)) else ""
    return (
        _without_inapplicable_media(css[: match.start()])
        + retained
        + _without_inapplicable_media(css[close + 1 :])
    )


def _global_token_names(css: str) -> tuple[set[str], set[str]]:
    # Literal text and comments are not declarations. Bind definitions to the
    # actual global rule body; an unrelated :root rule cannot bless .preview vars.
    plain = _without_inapplicable_media(_COMMENT_OR_STRING.sub("", css))
    definitions: set[str] = set()
    for header, body in re.findall(r"([^{}]+)\{([^{}]*)\}", plain):
        selectors = {part.strip() for part in header.rsplit(";", 1)[-1].split(",")}
        if selectors & {":root", "html", "html:root"}:
            definitions.update(
                re.findall(r"(--(?:color|space|font|radius|shadow)-[\w-]+)\s*:", body)
            )
    return definitions, set(re.findall(r"var\(\s*(--[\w-]+)", plain))


def _without_comments(text: str) -> str:
    return _COMMENT_OR_STRING.sub(lambda match: match[1] or "", text)


def has_reachable_css_theme(project: Path, frozen: Mapping[Path, bytes]) -> bool:
    """Use only already-frozen local files; a filename/comment alone is not wiring.

    Every detected HTML/framework entry must reach a global token definition and
    its use. Test files and unimported styles cannot establish this capability.
    Existing provider-specific recognition remains with the caller.
    """
    sources = {
        p: _without_comments(data.decode("utf-8", errors="replace"))
        for p, data in frozen.items()
        if p.suffix.lower() in {*_EXTENSIONS, ".html", ".htm"}
        and not any(
            part.lower() in {"test", "tests", "__tests__"} for part in p.relative_to(project).parts
        )
        and not re.search(r"\.(?:test|spec)\.[^.]+$", p.name)
    }
    entries = [
        p
        for p in sources
        if p.suffix.lower() in {".html", ".htm"}
        or (
            p.stem in {"layout", "_app"}
            and any(part in {"app", "pages"} for part in p.relative_to(project).parts)
        )
    ]
    if not entries:
        return False

    def resolve(owner: Path, name: str) -> Path | None:
        if not name or "\\" in name or ":" in name or name.startswith("//"):
            return None
        name = name.split("?", 1)[0].split("#", 1)[0]
        bases = (
            [owner.parent / name]
            if not name.startswith("/")
            else [project / "frontend" / name.lstrip("/"), project / name.lstrip("/")]
        )
        for base in bases:
            candidates = [
                base,
                *(Path(str(base) + ext) for ext in _EXTENSIONS),
                *(base / ("index" + ext) for ext in _EXTENSIONS),
            ]
            for candidate in candidates:
                target = candidate.resolve()
                if target.is_relative_to(project) and target in sources:
                    return target
        return None

    def entry_wired(entry: Path) -> bool:
        visited: set[Path] = set()
        pending = [entry]
        while pending:
            path = pending.pop()
            if path in visited:
                continue
            visited.add(path)
            content = sources[path]
            imports = _leading_imports(
                content, css=path.suffix.lower() in {".css", ".scss", ".less"}
            )
            if path.suffix.lower() in {".html", ".htm"}:
                parser = _AppliedHTMLAssets()
                parser.feed(content)
                parser.close()
                imports.extend(parser.imports)
            for name in imports:
                target = resolve(path, name)
                if target is not None:
                    pending.append(target)
        css = "\n".join(
            sources[p] for p in visited if p.suffix.lower() in {".css", ".scss", ".less"}
        )
        definitions, uses = _global_token_names(css)
        return bool(definitions & uses)

    return all(entry_wired(entry) for entry in entries)
