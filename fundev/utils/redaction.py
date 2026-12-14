"""Redact known secret forms before persisting diagnostic text."""

from __future__ import annotations

import re

_KEY = r"(?:[\w-]+[_-])?(?:password|passwd|token|secret|api[_-]?key|credential)\b"
_LABEL = re.compile(
    rf"""(?i)(--{_KEY}[ \t]+|\b{_KEY}["']?[ \t]*[:=][ \t]*)"""
    r"""(?:"(?:\\.|[^"\\])*"|'(?:\\.|[^'\\])*'|[^\s,;]+)"""
)

_REDACT_PATTERNS: tuple[tuple[re.Pattern[str], str], ...] = (
    (re.compile(r"[A-Za-z]:\\Users\\[^\\\s\"']+"), "<USER_HOME>"),
    (re.compile(r"/(?:Users|home)/[^/\s\"']+"), "<USER_HOME>"),
    (re.compile(r"\bAKIA[0-9A-Z]{16}\b"), "<REDACTED_AWS_KEY>"),
    (
        re.compile(r"\b(?:ghp_[A-Za-z0-9]{12,}|github_pat_[A-Za-z0-9_]{12,})\b"),
        "<REDACTED_GH_TOKEN>",
    ),
    (re.compile(r"\bsk-[A-Za-z0-9_-]{12,}(?![A-Za-z0-9_-])"), "<REDACTED_API_KEY>"),
    (re.compile(r"(Bearer\s+)[A-Za-z0-9._\-]+", re.IGNORECASE), r"\1<REDACTED_TOKEN>"),
    (re.compile(r"(https?://[^:/\s]+:)[^@\s]+@"), r"\1<REDACTED>@"),
)


def redact_secrets(
    text: str, explicit_values: tuple[str, ...] = (), *, hide_home: bool = False
) -> str:
    """Preserve diagnostic context and mask credentials in values and arguments."""
    cleaned = str(text or "")
    for value in explicit_values:
        if value:
            cleaned = cleaned.replace(value, "***REDACTED***")
    for pattern, replacement in _REDACT_PATTERNS:
        if hide_home or replacement != "<USER_HOME>":
            cleaned = pattern.sub(replacement, cleaned)
    return _LABEL.sub(r"\g<1>***REDACTED***", cleaned)
