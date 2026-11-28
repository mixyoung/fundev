"""Load an exact historical renderer for migration fixtures, never current output."""

import subprocess
import sys
from functools import lru_cache
from pathlib import Path
from types import ModuleType


@lru_cache
def frozen_skill_template(commit: str):
    source = subprocess.check_output(
        ["git", "show", f"{commit}:super_dev/skills/skill_template.py"],
        cwd=Path(__file__).resolve().parents[2],
    ).decode("utf-8")
    name = "super_dev.skills._fixture_" + commit
    module = ModuleType(name)
    module.__package__ = "super_dev.skills"
    sys.modules[name] = module
    exec(compile(source, name, "exec"), module.__dict__)
    return module.SkillTemplate
