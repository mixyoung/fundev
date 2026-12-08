"""Run pytest after loading it, with per-session user directories isolated."""

from __future__ import annotations

import os
import sys
import tempfile
from pathlib import Path

import pytest


def main() -> int:
    with tempfile.TemporaryDirectory(prefix="super-dev-pytest-") as directory:
        root = Path(directory)
        home = root / "home"
        home.mkdir()
        os.environ.update(
            {
                "HOME": str(home),
                "USERPROFILE": str(home),
                "CODEX_HOME": str(home / ".codex"),
                "DSH_HOME": str(home / ".dsh"),
                "XDG_CONFIG_HOME": str(home / ".config"),
                "XDG_DATA_HOME": str(home / ".local" / "share"),
                "XDG_CACHE_HOME": str(home / ".cache"),
                "XDG_STATE_HOME": str(home / ".local" / "state"),
                "APPDATA": str(home / "AppData" / "Roaming"),
                "LOCALAPPDATA": str(home / "AppData" / "Local"),
                "TEMP": str(root),
                "TMP": str(root),
            }
        )
        if os.name == "nt":
            os.environ["HOMEDRIVE"] = home.drive
            os.environ["HOMEPATH"] = str(home)[len(home.drive) :]
        arguments = sys.argv[1:]
        if not any(
            argument == "--basetemp" or argument.startswith("--basetemp=") for argument in arguments
        ):
            arguments = [*arguments, f"--basetemp={root / 'pytest'}"]
        print(f"ISOLATED_PYTEST_HOME={home}")
        # pytest and its entry-point metadata were loaded before switching HOME.
        return pytest.main(arguments)


if __name__ == "__main__":
    raise SystemExit(main())
