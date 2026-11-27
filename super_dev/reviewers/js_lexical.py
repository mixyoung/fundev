"""Small lexical mask for deterministic JS/TS probes, not a language parser.

Strings, template literals and comments are opaque. Offsets and newlines are
preserved, allowing probes to verify that a match begins in executable code.
Template interpolation and JSX expression semantics are deliberately not inferred.
"""

from __future__ import annotations

import re

_OPAQUE = re.compile(
    r"//[^\n]*|/\*[\s\S]*?\*/|'(?:\\[\s\S]|[^'\\])*'|"
    r'"(?:\\[\s\S]|[^"\\])*"|`(?:\\[\s\S]|[^`\\])*`'
)


def mask_js_noncode(source: str) -> tuple[str, list[tuple[int, str]]]:
    comments: list[tuple[int, str]] = []

    def mask(match: re.Match[str]) -> str:
        text = match.group()
        if text.startswith(("//", "/*")):
            comments.append((match.start(), text))
        return "".join("\n" if char == "\n" else " " for char in text)

    return _OPAQUE.sub(mask, source), comments
