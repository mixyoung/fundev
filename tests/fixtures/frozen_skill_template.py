"""Load byte-verified historical renderers without importing current implementations."""

import re
import subprocess
import sys
from functools import lru_cache
from hashlib import sha256
from pathlib import Path
from types import ModuleType

INITIAL_RENDER_COMMIT = "26b0cb6c98e723b8c12c4d721785a9cb91d6f761"
DSH_RENDER_COMMIT = "3565e928c09c30a0db25eb46e2d91e8802dd6bcd"
UI_EVIDENCE_RENDER_COMMIT = "56c9e461529996cf370f06aecf0d63472b97f0f5"

_TEMPLATE_PINS = {
    INITIAL_RENDER_COMMIT: "0665d50683ac0f82a197a3f0970b039e2d777884621f98956035799d7ce2a494",
    DSH_RENDER_COMMIT: "834360500c84759f3eca327344a27ce55cd08574da4a278282013ec9fc3f9360",
    UI_EVIDENCE_RENDER_COMMIT: "70a576bee0e29e19da2d6b562e65f1306bd57aedb73a577b7166cb4b0970affe",
}


def verified_historical_blob(commit: str, path: str, expected_sha256: str) -> bytes:
    """Reject ambiguous commits and altered bytes before a caller can evaluate them."""
    if not re.fullmatch(r"[0-9a-f]{40}", commit):
        raise ValueError("historical fixture requires a full commit object ID")
    data = subprocess.check_output(
        ["git", "--no-replace-objects", "show", "--no-textconv", f"{commit}:{path}"],
        cwd=Path(__file__).resolve().parents[2],
    )
    if sha256(data).hexdigest() != expected_sha256:
        raise ValueError(f"historical fixture digest mismatch: {commit}:{path}")
    return data


@lru_cache
def frozen_skill_template(commit: str):
    source = verified_historical_blob(
        commit, "super_dev/skills/skill_template.py", _TEMPLATE_PINS[commit]
    )
    name = "super_dev.skills._fixture_" + commit
    module = ModuleType(name)
    module.__package__ = "super_dev.skills"
    sys.modules[name] = module
    exec(compile(source, name, "exec"), module.__dict__)
    return module.SkillTemplate
