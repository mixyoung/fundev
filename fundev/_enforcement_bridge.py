"""Thin bridge so integrations.manager can call enforcement without circular imports."""

from __future__ import annotations

from pathlib import Path


def auto_install_enforcement(project_dir: Path, host: str = "claude-code") -> list[Path]:
    """Write only the selected project's hooks. Surface failures to the installer."""
    from .enforcement.host_hooks import HostHooksConfigurator

    return [HostHooksConfigurator(project_dir).install_hooks(host)]
