"""Session artifact writes must stay inside the owned project directory."""

import os
import subprocess
from pathlib import Path

import pytest

from super_dev.session.brief import SessionBrief, pin_primary_objective


def _link(link: Path, target: Path, directory: bool = False) -> None:
    try:
        link.symlink_to(target, target_is_directory=directory)
    except OSError as exc:
        if directory and os.name == "nt":
            result = subprocess.run(
                ["cmd", "/d", "/c", "mklink", "/J", str(link), str(target)],
                capture_output=True,
                check=False,
            )
            if result.returncode == 0:
                return
        pytest.skip(f"Symlink creation is unavailable: {exc}")


@pytest.mark.parametrize("operation", ["save", "update", "sync", "anchor"])
@pytest.mark.parametrize("link_parent", [False, True])
def test_session_writes_reject_links_without_changing_outside_files(
    tmp_path, operation, link_parent
):
    project = tmp_path / "project"
    outside = tmp_path / "outside"
    project.mkdir()
    outside.mkdir()
    filename = "primary-task.json" if operation == "anchor" else "SESSION_BRIEF.md"
    target = outside / filename
    original = (
        '{"objective": "outside"}'
        if operation == "anchor"
        else "# Brief\n- 来源工作项: outside\n- 状态修订: 1\n## Current State\nkeep\n"
    )
    target.write_text(original, encoding="utf-8")
    state_dir = project / ".super-dev"
    if link_parent:
        _link(state_dir, outside, directory=True)
    else:
        state_dir.mkdir()
        _link(state_dir / filename, target)

    with pytest.raises(ValueError, match="连接点|符号链接"):
        if operation == "save":
            SessionBrief.save(project, {"Current State": "new"})
        elif operation == "update":
            SessionBrief.update_section(project, "Current State", "new")
        elif operation == "sync":
            SessionBrief.sync_parking_lot(project)
        else:
            pin_primary_objective(project, "new", force=True)

    assert target.read_text(encoding="utf-8") == original
    assert set(outside.iterdir()) == {target}


def test_session_atomic_replace_does_not_truncate_a_linked_inode(tmp_path):
    outside = tmp_path / "outside.md"
    original = "outside must remain unchanged"
    outside.write_text(original, encoding="utf-8")
    project = tmp_path / "project"
    state = project / ".super-dev"
    state.mkdir(parents=True)
    target = state / "SESSION_BRIEF.md"
    os.link(outside, target)

    SessionBrief.save(project, {"Current State": "new"})

    assert outside.read_text(encoding="utf-8") == original
    assert SessionBrief.load(project)["Current State"] == "new"


def test_session_writes_reject_windows_reparse_attributes(tmp_path, monkeypatch):
    from types import SimpleNamespace

    project = tmp_path / "project"
    state = project / ".super-dev"
    state.mkdir(parents=True)
    target = state / "SESSION_BRIEF.md"
    target.write_text("untouched", encoding="utf-8")
    original_lstat = Path.lstat

    def lstat(path):
        if path == state:
            return SimpleNamespace(st_mode=0o040755, st_file_attributes=0x400)
        return original_lstat(path)

    monkeypatch.setattr(Path, "lstat", lstat)
    with pytest.raises(ValueError, match="连接点|符号链接"):
        SessionBrief.save(project, {"Current State": "new"})
    assert target.read_text(encoding="utf-8") == "untouched"
