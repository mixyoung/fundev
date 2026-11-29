"""Read-only debt reporting stays parseable and cannot claim verification."""

import json

import pytest
from rich.console import Console

from super_dev.cli import SuperDevCLI
from super_dev.enforcement.edit_debt import EditDebtTracker


@pytest.mark.parametrize("width", [40, 120])
@pytest.mark.parametrize("clear_requested", [False, True])
def test_debt_query_json_preserves_ledger_and_command_routing(
    tmp_path, monkeypatch, capsys, width, clear_requested
):
    monkeypatch.chdir(tmp_path)
    tracker = EditDebtTracker(tmp_path)
    path = "src/" + "long_component_name_" * 6 + ".py"
    tracker.record_edit(path, tool_name="Edit")
    before = tracker.debt_file.read_bytes()
    cli = SuperDevCLI()
    cli.console = Console(width=width, force_terminal=False)
    arguments = ["enforce", "check-debt", "--json", "--command", "reported pytest run"]
    if clear_requested:
        arguments.append("--clear-verified")

    result = cli.run(arguments)

    payload = json.loads(capsys.readouterr().out)
    assert result == (1 if clear_requested else 0)
    assert payload["cleared"] is False
    assert tracker.debt_file.read_bytes() == before
    if not clear_requested:
        assert payload["state"]["pending_files"] == [path]
    else:
        assert "不能手工宣称已验证" in payload["error"]
