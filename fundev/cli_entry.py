"""Lightweight console entry so the terminal responds before loading the full CLI."""

from __future__ import annotations

import os
import sys


def announce_startup(argv: list[str]) -> None:
    command = next((arg for arg in argv if not arg.startswith("-")), "")
    if {"--json", "--quiet", "-h", "--help"}.intersection(argv):
        return
    if command == "update":
        print("Fundev Update 正在启动...", file=sys.stderr, flush=True)
    elif command == "doctor":
        print("Fundev Doctor 正在检查项目接入...", file=sys.stderr, flush=True)


def main() -> int:
    announce_startup(sys.argv[1:])
    # Windows launchers embed a ZIP. Package discovery can keep this ZIP
    # open for the lifetime of the interpreter and prevent even renaming it.
    if (
        sys.platform == "win32"
        and "update" in sys.argv[1:]
        and sys.path
        and os.path.basename(sys.path[0]).lower() == "fundev.exe"
        and os.path.splitext(os.path.normcase(sys.path[0]))[0]
        == os.path.splitext(os.path.normcase(sys.argv[0]))[0]
    ):
        sys.path.pop(0)

    from .cli import main as run_cli

    return run_cli()


if __name__ == "__main__":
    sys.exit(main())
