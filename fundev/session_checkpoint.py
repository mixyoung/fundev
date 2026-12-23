"""Session checkpoint — save/restore pipeline state for crash recovery."""

import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from .atomic_io import atomic_write_text

CHECKPOINT_DIR = ".fundev/checkpoints/sessions"


def save_checkpoint(project_dir: Path, phase: str, context: dict[str, Any]) -> Path:
    """Save a checkpoint after completing a phase."""
    return atomic_write_text(
        project_dir / CHECKPOINT_DIR / "latest.json", checkpoint_text(phase, context)
    )


def checkpoint_text(phase: str, context: dict[str, Any]) -> str:

    checkpoint = {
        "phase": phase,
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "completed_phases": context.get("completed_phases", []),
        "user_input": {
            k: v
            for k, v in context.get("user_input", {}).items()
            if isinstance(v, str | int | float | bool | list)
        },
        "metadata": context.get("metadata", {}),
    }

    return json.dumps(checkpoint, ensure_ascii=False, indent=2)
