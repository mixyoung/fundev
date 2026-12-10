from __future__ import annotations

import os
import subprocess
import sys
from pathlib import Path

import pytest

from fundev.config.manager import ConfigManager
from fundev.skills import SkillManager
from fundev.state_store import StateStore


def test_config_uses_only_the_declared_project_file(tmp_path: Path) -> None:
    unrelated = tmp_path / "other.yaml"
    unrelated.write_text("name: unrelated\n", encoding="utf-8")
    manager = ConfigManager(tmp_path)

    assert manager.config.name == "my-project"
    assert manager.config_path == tmp_path / "fundev.yaml"
    assert not manager.config_path.exists()
    assert unrelated.read_text(encoding="utf-8") == "name: unrelated\n"


def test_state_uses_only_the_declared_directory(tmp_path: Path) -> None:
    unrelated = tmp_path / ".other-state" / "workflow-state.json"
    unrelated.parent.mkdir()
    unrelated.write_text('{"work_item_id":"unrelated"}', encoding="utf-8")
    store = StateStore(tmp_path)

    assert store.load_workflow() == {}
    assert store.state_dir == tmp_path / ".fundev"
    store.commit_workflow({"work_item_id": "current", "status": "research"})
    assert unrelated.read_text(encoding="utf-8") == '{"work_item_id":"unrelated"}'
    assert store.workflow_path.is_file()


def test_only_fundev_language_env_selects_locale() -> None:
    root = Path(__file__).resolve().parents[2]
    env = os.environ.copy()
    env.pop("FUNDEV_LANG", None)
    env["UNRELATED_LANG"] = "en"
    command = [sys.executable, "-c", "from fundev.i18n import get_locale; print(get_locale())"]

    default = subprocess.run(command, cwd=root, env=env, text=True, capture_output=True)
    assert default.returncode == 0, default.stderr
    assert default.stdout.strip() == "zh"

    env["FUNDEV_LANG"] = "en"
    current = subprocess.run(command, cwd=root, env=env, text=True, capture_output=True)
    assert current.returncode == 0, current.stderr
    assert current.stdout.strip() == "en"


def test_builtin_skill_source_uses_current_fundev_names(tmp_path: Path) -> None:
    manager = SkillManager(tmp_path)

    with pytest.raises(FileNotFoundError):
        manager.install(source="unknown-built-in", target="claude-code")

    result = manager.install(source="fundev", target="claude-code", name="fundev-jam")
    assert result.path.name == "fundev-jam"
    assert "FUNDEV_JAM_FLOW_CONTRACT_V1" in (result.path / "SKILL.md").read_text(encoding="utf-8")
