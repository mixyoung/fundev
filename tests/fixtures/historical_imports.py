"""Test-only package resolution for renderers loaded from historical Git objects."""

from __future__ import annotations

import sys
from pathlib import Path
from types import ModuleType

from fundev import __version__
from fundev import integrations as current_integrations
from fundev import skills as current_skills


def ensure_historical_imports() -> None:
    """Resolve historical relative imports without installing a production alias."""

    root = Path(__file__).resolve().parents[2]
    packages = {
        "super_dev": "fundev",
        "super_dev.skills": "fundev/skills",
        "super_dev.integrations": "fundev/integrations",
    }
    for name, relative in packages.items():
        existing = sys.modules.get(name)
        if existing is not None and getattr(existing, "_historical_fixture_root", None) == str(
            root
        ):
            continue
        module = ModuleType(name)
        module.__path__ = [str(root / relative)]  # type: ignore[attr-defined]
        module.__package__ = name
        module._historical_fixture_root = str(root)  # type: ignore[attr-defined]
        if name == "super_dev":
            module.__version__ = __version__
        source = {
            "super_dev.skills": current_skills,
            "super_dev.integrations": current_integrations,
        }.get(name)
        if source is not None:
            for attribute in getattr(source, "__all__", ()):
                setattr(module, attribute, getattr(source, attribute))
        sys.modules[name] = module
        if "." in name:
            parent_name, child_name = name.rsplit(".", 1)
            parent = sys.modules.get(parent_name)
            if parent is not None:
                setattr(parent, child_name, module)
