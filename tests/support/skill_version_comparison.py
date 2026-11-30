"""Compare current template policy bytes while allowing only release metadata.

This is not a historical install producer. Migration fixtures must continue to
use frozen_skill_template and retain their original recorded byte hashes.
"""

import re

import yaml

from super_dev import __version__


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
