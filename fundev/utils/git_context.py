"""Avoid Git process startup when an explicit discovery boundary rules it out."""

import os
from pathlib import Path


def outside_git_repository(directory: Path) -> bool:
    """Prove absence inside a single plain Git ceiling. Defer to Git on any doubt.

    Unversioned temporary projects are frequent during verification. Walk only
    inside their declared discovery boundary, without caching a negative result
    across a git init, worktree change or change of environment.
    """
    ceiling = os.environ.get("GIT_CEILING_DIRECTORIES", "")
    if (
        not ceiling
        or os.pathsep in ceiling
        or any(key in os.environ for key in ("GIT_DIR", "GIT_WORK_TREE", "GIT_COMMON_DIR"))
    ):
        return False
    limit = Path(ceiling)
    if not limit.is_absolute():
        return False
    try:
        current = directory.resolve(strict=True)
        if limit != limit.resolve(strict=True) or limit not in current.parents:
            return False
        while current != limit:
            for name in (".git", "HEAD"):
                try:
                    (current / name).lstat()
                    return False
                except FileNotFoundError:
                    continue
            current = current.parent
        return True
    except (OSError, RuntimeError, ValueError):
        return False
