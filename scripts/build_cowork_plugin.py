"""Build an opt-in Claude Cowork test bundle from the same two project Skills."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile

from fundev import __version__
from fundev.skills.skill_template import SkillTemplate


def build(destination: Path) -> None:
    manifest = {
        "name": "fundev-cowork",
        "version": __version__,
        "description": "Experimental Fundev stage checks for local Cowork tasks. Requires Fundev in the task Python environment.",
    }
    guard = {
        "type": "command",
        "command": "python3 -I -B -X utf8 -m fundev.enforcement.cowork",
        "timeout": 20,
        "onFailure": "block",
    }
    hooks = {"hooks": {"PreToolUse": [{"matcher": "", "hooks": [guard]}]}}
    with ZipFile(destination, "x", compression=ZIP_DEFLATED) as bundle:
        bundle.writestr(".claude-plugin/plugin.json", json.dumps(manifest, indent=2))
        bundle.writestr("hooks/hooks.json", json.dumps(hooks, indent=2))
        for name in ("fundev", "fundev-jam"):
            skill = SkillTemplate.for_builtin(name, "claude-code")
            bundle.writestr(f"skills/{name}/SKILL.md", skill.render("claude-code"))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("destination", type=Path)
    build(parser.parse_args().destination)
