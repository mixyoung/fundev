"""Session checkpoint — save/restore pipeline state for crash recovery."""

import json
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

from .atomic_io import atomic_write_text

CHECKPOINT_DIR = ".fundev/checkpoints/sessions"


def save_checkpoint(project_dir: Path, phase: str, context: dict[str, Any]) -> Path:
    """Save a checkpoint after completing a phase."""
    return atomic_write_text(
        project_dir / CHECKPOINT_DIR / "latest.json", checkpoint_text(phase, context)
    )


def _safe(value: Any) -> Any:
    import re

    from .utils.redaction import redact_secrets

    if isinstance(value, dict):
        return {
            k: (
                "***"
                if re.search(
                    r"(?i)password|passwd|token|secret|api[_-]?key|credential|authorization|cookie",
                    str(k),
                )
                else _safe(v)
            )
            for k, v in value.items()
        }
    if isinstance(value, (list, tuple)):
        return [_safe(v) for v in value]
    return redact_secrets(value, hide_home=True) if isinstance(value, str) else value


def checkpoint_text(phase: str, context: dict[str, Any]) -> str:

    checkpoint = {
        "phase": phase,
        "timestamp": datetime.now(UTC).isoformat(),
        "completed_phases": context.get("completed_phases", []),
        "user_input": {
            k: v
            for k, v in context.get("user_input", {}).items()
            if isinstance(v, str | int | float | bool | list)
        },
        "metadata": context.get("metadata", {}),
    }

    return json.dumps(_safe(checkpoint), ensure_ascii=False, indent=2)
