"""Offline maintenance must not perform an incidental release lookup."""

import pytest

from super_dev import version_check
from super_dev.cli import SuperDevCLI


@pytest.mark.parametrize(
    ("arguments", "environment"),
    [(["help"], "1"), (["help"], "true"), (["pipeline", "fixture", "--offline"], "")],
)
def test_offline_commands_do_not_probe_release_channel(
    tmp_path, monkeypatch, arguments, environment
):
    monkeypatch.chdir(tmp_path)
    monkeypatch.setenv("SUPER_DEV_DISABLE_WEB", environment)
    calls = []
    monkeypatch.setattr(version_check, "check_for_update", lambda: calls.append("probe"))
    cli = SuperDevCLI()
    monkeypatch.setattr(cli, "_cmd_pipeline", lambda args: 0)
    assert cli.run(arguments) == 0
    assert calls == []


def test_online_notification_behavior_is_preserved(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    monkeypatch.delenv("SUPER_DEV_DISABLE_WEB", raising=False)
    calls = []
    monkeypatch.setattr(version_check, "check_for_update", lambda: calls.append("probe"))
    assert SuperDevCLI().run(["help"]) == 0
    assert calls == ["probe"]
