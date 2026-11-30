"""Internal pytest observer for explicit development verification only.

Loaded from this installed Core file, not from project configuration. It records
collection changes regardless of terminal verbosity; it does not select tests or
supply a result. Project tests remain trusted local executable code, not a sandbox.
"""

from __future__ import annotations

import json
import os
from collections.abc import Iterator
from pathlib import Path
from typing import Any

import pytest

_collected: list[str] = []
_selected: list[str] = []
_deselected = 0
_complete = False


def pytest_sessionstart(session: Any) -> None:
    global _collected, _selected, _deselected, _complete
    _collected, _selected, _deselected, _complete = [], [], 0, False


@pytest.hookimpl(hookwrapper=True, tryfirst=True)
def pytest_collection_modifyitems(items: list[Any]) -> Iterator[None]:
    global _collected, _selected
    _collected = [item.nodeid for item in items]
    yield
    _selected = [item.nodeid for item in items]


def pytest_deselected(items: list[Any]) -> None:
    global _deselected
    _deselected += len(items)


def pytest_collection_finish(session: Any) -> None:
    global _selected, _complete
    _selected = [item.nodeid for item in session.items]
    _complete = True


@pytest.hookimpl(trylast=True)
def pytest_sessionfinish(session: Any, exitstatus: int) -> None:
    path = Path(os.environ["SUPER_DEV_PYTEST_RECEIPT"])
    payload = {
        "schema_version": 1,
        "receipt_id": os.environ["SUPER_DEV_PYTEST_RECEIPT_ID"],
        "collection_complete": _complete,
        "collected": _collected,
        "selected": _selected,
        "deselected": _deselected,
        "exit_code": int(exitstatus),
    }
    path.write_text(json.dumps(payload, ensure_ascii=False), encoding="utf-8")
