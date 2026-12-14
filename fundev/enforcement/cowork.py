"""Optional Cowork plugin entry. Runs in the task environment, not on a remote PC."""

from __future__ import annotations

import json
import sys
from pathlib import Path

from ..user_directories import ensure_plain_path
from .hook_runner import run_hook_event


def main() -> int:
    try:
        payload = json.load(sys.stdin)
        cwd = Path(payload["cwd"])
        if not cwd.is_absolute() or ".." in cwd.parts:
            raise ValueError("invalid project path")
        ensure_plain_path(cwd)
        for root in (cwd, *cwd.parents):
            if (root / ".fundev").exists():
                result = run_hook_event(root, event="pre-tool", payload=payload)
                if result["exit_code"]:
                    print(result["output"], file=sys.stderr)
                return int(result["exit_code"])
            if (root / ".git").exists():
                break
        # An account plugin may also load outside managed Fundev projects.
        return 0
    except Exception:
        print("Fundev: 无法核对 Cowork 工作目录或 Core 状态。", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
