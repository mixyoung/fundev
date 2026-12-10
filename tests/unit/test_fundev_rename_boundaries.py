from __future__ import annotations

import os
import subprocess
import sys
from pathlib import Path

import pytest

from fundev.config.manager import ConfigManager
from fundev.skills import SkillManager
from fundev.state_store import StateStore
from tests.fixtures.legacy_names import (
    LEGACY_CONFIG_FILENAME,
    LEGACY_ENV_PREFIX,
    LEGACY_SKILL_NAME,
    LEGACY_STATE_DIR,
)


def test_historical_config_is_not_loaded_or_renamed(tmp_path: Path) -> None:
    historical = tmp_path / LEGACY_CONFIG_FILENAME
    historical.write_text("name: historical-only\n", encoding="utf-8")

    manager = ConfigManager(tmp_path)

    assert manager.config.name == "my-project"
    assert manager.config_path == tmp_path / "fundev.yaml"
    assert not manager.config_path.exists()
    assert historical.read_text(encoding="utf-8") == "name: historical-only\n"


def test_historical_state_is_not_loaded_or_removed(tmp_path: Path) -> None:
    historical = tmp_path / LEGACY_STATE_DIR / "workflow-state.json"
    historical.parent.mkdir()
    historical.write_text('{"work_item_id":"historical-only"}', encoding="utf-8")

    store = StateStore(tmp_path)

    assert store.load_workflow() == {}
    assert store.state_dir == tmp_path / ".fundev"
    store.commit_workflow({"work_item_id": "current", "status": "research"})
    assert historical.read_text(encoding="utf-8") == '{"work_item_id":"historical-only"}'
    assert store.workflow_path.is_file()


def test_historical_environment_prefix_does_not_select_locale(tmp_path: Path) -> None:
    root = Path(__file__).resolve().parents[2]
    env = os.environ.copy()
    env.pop("FUNDEV_LANG", None)
    env[LEGACY_ENV_PREFIX + "LANG"] = "en"
    command = [sys.executable, "-c", "from fundev.i18n import get_locale; print(get_locale())"]

    historical = subprocess.run(command, cwd=root, env=env, text=True, capture_output=True)
    assert historical.returncode == 0, historical.stderr
    assert historical.stdout.strip() == "zh"

    env["FUNDEV_LANG"] = "en"
    current = subprocess.run(command, cwd=root, env=env, text=True, capture_output=True)
    assert current.returncode == 0, current.stderr
    assert current.stdout.strip() == "en"


def test_historical_builtin_skill_source_is_not_recognized(tmp_path: Path) -> None:
    manager = SkillManager(tmp_path)

    with pytest.raises(FileNotFoundError):
        manager.install(source=LEGACY_SKILL_NAME, target="claude-code")

    assert not (Path.home() / ".claude" / "skills" / LEGACY_SKILL_NAME).exists()
