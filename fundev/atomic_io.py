"""Small atomic writers for governance state and evidence files."""

from __future__ import annotations

import os
import tempfile
from pathlib import Path


def atomic_write_text(path: Path, content: str, *, encoding: str = "utf-8") -> Path:
    """Replace *path* atomically with a fully written sibling temporary file."""

    return atomic_write_bytes(path, content.encode(encoding))


def atomic_write_bytes(path: Path, content: bytes) -> Path:
    """Replace a file with its exact bytes, including binary delivery artifacts."""
    target = Path(path)
    target.parent.mkdir(parents=True, exist_ok=True)
    descriptor, temporary_name = tempfile.mkstemp(
        dir=str(target.parent),
        prefix=f".{target.name}.",
        suffix=".tmp",
    )
    temporary = Path(temporary_name)
    try:
        with os.fdopen(descriptor, "wb") as handle:
            handle.write(content)
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(temporary, target)
    except Exception:
        try:
            temporary.unlink(missing_ok=True)
        except OSError:
            pass
        raise
    return target


__all__ = ["atomic_write_bytes", "atomic_write_text"]
