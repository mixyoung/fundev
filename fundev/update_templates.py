"""Known pristine project text rendered by v4.0.2 (5086a7f7) and v4.1.0, LF-normalized."""

from __future__ import annotations

from pathlib import Path

from .integrations.install_manifest import load_install_manifest
from .integrations.managed_content import digest
from .integrations.manager import IntegrationManager

# SkillTemplate.for_builtin(name, host).render(host), standard then JAM.
# DSH and Windsurf retain their own ownership checks.
_SKILLS_402 = {
    "claude-code": (
        "483a56edbaed447d20cee793f204f7cc4026a06ea981c9ef568419c92fd3eee8",
        "56bb1ecd2bfb8dafc15d13b2a451a390cf2fb76ce3ebe68413331c6d0f8cc0a2",
    ),
    "codex": (
        "b6ad96fb1d023366b9f2a967d7a79f8ad94d3bd8ef1599262ccfe8d181050c0a",
        "2867b3a52be0f4599ef25122ef047f77a6f51d766a5069ddecd5da9c623bdb3d",
    ),
    "default": (
        "33b842c9678099239bc2f7832a7b88e616aa32a34e77acf9627a59719769d9b1",
        "ec256dd38024691dc873674677c6df065c1ba62a2f014711cf6a14111355c1e5",
    ),
}
_SKILLS_410 = {
    "claude-code": (
        "5207e94d1a4ffdc179ef42ad4757b56d4f16e83008f676d7128420bc5916bb7f",
        "abf3335c75cc1fac9c6d8f3093ac73eae45f5b63286b7cfb7169906775df26f1",
    ),
    "codex": (
        "ddf7d8d29aac651053e056b568c9d736eeb65e800a3365ff75fd4371507f19c2",
        "9462ad30bd775e3b69c2b1c523affa09073fa213132348b71407550ccc50f70d",
    ),
    "default": (
        "afd7525991846f7868860af5672c3057d469354cc03f85476bbaaa539e7e2e58",
        "1af1861699cadea7f3eef57b097a53ceee9c9a15bb6568dea6dc9623e69a689c",
    ),
}
_PLUGIN_DOCS = {
    (
        "claude-code",
        "plugins/fundev-claude/README.md",
    ): "04b7ea5ed8bd448d3659a3cea41448591cc2260b391981e5b6f9c40fc41c6f7f",
    (
        "codex",
        "plugins/fundev-codex/README.md",
    ): "ac87cee131c10c334471573d260806e24f836960d8df179d7cd536ee26be9836",
}


def matches_project_template(project: Path, key: str, path: Path, text: str) -> bool:
    """Recover a skipped upgrade only for a declared, registered project file."""
    host = key.split("|", 1)[0]
    if host in {"deepseek-harness", "windsurf"} or not path.is_relative_to(project):
        return False
    entry = load_install_manifest(project)["targets"].get(host)
    if not isinstance(entry, dict):
        return False
    scopes = entry.get("scopes")
    paths = entry.get("paths")
    if (
        entry.get("host") != host
        or entry.get("family") != IntegrationManager.host_family(host)
        or not isinstance(scopes, dict)
        or scopes.get("project") is not True
        or not isinstance(paths, list)
        or not any(isinstance(p, str) and Path(p) == path for p in paths)
    ):
        return False

    checksum = digest(text.replace("\r\n", "\n").encode("utf-8"))
    if path.name == "SKILL.md" and path.parent.name in {"fundev", "fundev-jam"}:
        group = "codex" if host == "codex-cli" else host
        index = int(path.parent.name == "fundev-jam")
        return any(
            checksum == table.get(group, table["default"])[index]
            for table in (_SKILLS_402, _SKILLS_410)
        )
    return checksum == _PLUGIN_DOCS.get((host, path.relative_to(project).as_posix()))
