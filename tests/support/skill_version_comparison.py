"""Compare current template policy bytes while allowing only release metadata.

This is not a historical install producer. Migration fixtures must continue to
use frozen_skill_template and retain their original recorded byte hashes.
"""

import re

import yaml

from super_dev import __version__

# Current-to-historical comparison only. Never use this to render a historical install.
# Both names are intentional current-product copy changes; every other byte still matters.
_INTENTIONAL_COPY_TO_HISTORICAL = {
    "OpenCode, Grok Build, Antigravity": "OpenCode, Cursor, Antigravity",
    "## DSH 当前宿主与入口": "## DSH rc.5 宿主与入口",
}


def intentional_copy_comparison(text: str) -> str:
    """Normalize only the declared current-product naming changes for historical comparison."""
    for current, historical in _INTENTIONAL_COPY_TO_HISTORICAL.items():
        text = text.replace(current, historical)
    return text


def version_only_comparison(text: str, historical_version: str) -> str:
    start, frontmatter, body = text.split("---", 2)
    assert start == "", "expected canonical Skill frontmatter"
    metadata = yaml.safe_load(frontmatter)
    declared = metadata.get("version", metadata.get("metadata", {}).get("version"))
    assert str(declared) == __version__, "current renderer emitted a stale version"
    pattern = r'(?m)^(version: |  version: ")' + re.escape(__version__) + r'("?)$'
    frontmatter, count = re.subn(
        pattern,
        lambda match: match[1] + historical_version + match[2],
        frontmatter,
    )
    assert count == 1, "only one current release version field is allowed"
    version_lines = [line for line in body.splitlines() if line.startswith("> 版本: ")]
    assert len(version_lines) <= 1
    if version_lines:
        current = f"> 版本: {__version__} | 适用工具:"
        assert version_lines[0].startswith(current), "current body emitted a stale version"
        body = re.sub(
            r"(?m)^" + re.escape(current),
            lambda _match: f"> 版本: {historical_version} | 适用工具:",
            body,
            count=1,
        )
    return start + "---" + frontmatter + "---" + body
