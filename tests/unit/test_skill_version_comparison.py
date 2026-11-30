"""Release metadata may change; historical policy bytes must not be weakened."""

import pytest

from super_dev import __version__
from super_dev.skills.skill_template import SkillTemplate
from tests.support.skill_version_comparison import version_only_comparison


@pytest.mark.parametrize("host", ["claude-code", "codex-cli", "deepseek-harness"])
@pytest.mark.parametrize("name", ["super-dev", "super-dev-seeai"])
def test_comparison_preserves_every_non_version_byte(host, name):
    text = SkillTemplate.for_builtin(name, host).render(host)
    normalized = version_only_comparison(text, "2.6.0")
    extra = f"\nPolicy text and examples mentioning {__version__} must remain unchanged.\n"
    assert version_only_comparison(text + extra, "2.6.0") == normalized + extra
    changed = text.replace("research", "changed-research-policy", 1)
    assert changed != text
    assert version_only_comparison(changed, "2.6.0") != normalized


def test_stale_current_metadata_is_not_hidden():
    with pytest.raises(AssertionError, match="stale version"):
        version_only_comparison("---\nversion: 0.0.1\n---\npolicy\n", "2.6.0")


def test_stale_body_version_is_not_hidden():
    text = f"---\nversion: {__version__}\n---\n> 版本: 0.0.1 | 适用工具: fixture\n"
    with pytest.raises(AssertionError, match="stale version"):
        version_only_comparison(text, "2.6.0")
