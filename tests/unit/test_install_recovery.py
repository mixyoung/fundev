"""Installation ownership, recovery and final CLI reporting in isolated projects."""

import json

import pytest

from fundev.cli import FundevCLI
from fundev.integrations import IntegrationManager
from fundev.integrations.managed_content import ownership, save_record


@pytest.fixture
def cli(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    monkeypatch.setenv("FUNDEV_DISABLE_WEB", "1")
    return FundevCLI()


def install(cli, host, force=False):
    return cli.run(["install", "--host", host, "--yes", *(["--force"] if force else [])])


@pytest.mark.parametrize(
    "host,relative",
    [
        ("deepseek-harness", "AGENTS.local.md"),
        ("claude-code", "CLAUDE.md"),
        ("claude-code", ".claude/CLAUDE.md"),
    ],
)
@pytest.mark.parametrize("force", [False, True])
def test_reinstall_recreates_only_missing_generated_rule(cli, tmp_path, host, relative, force):
    assert install(cli, host) == 0
    path = tmp_path / relative
    expected = path.read_bytes()
    (key,) = [key for key in ownership(tmp_path) if key.startswith(f"{path}|")]
    record = ownership(tmp_path)[key]
    assert record["original_exists"] is False
    # Previous versions may lack host, surface and template metadata.
    save_record(
        tmp_path,
        key,
        {k: record[k] for k in ("sha256", "original_exists", "prefix_hex", "pending_sha256")},
    )
    path.unlink()
    assert install(cli, host, force) == 0
    assert path.read_bytes() == expected
    assert ownership(tmp_path)[key]["original_exists"] is False
    assert install(cli, host) == 0
    assert path.read_bytes() == expected


@pytest.mark.parametrize("force", [False, True])
def test_missing_user_rule_preserves_ownership_and_fails_contract(cli, tmp_path, capsys, force):
    path = tmp_path / "CLAUDE.md"
    path.write_bytes(b"# Personal instructions")
    host = "claude-code"
    assert install(cli, host) == 0
    capsys.readouterr()
    before = ownership(tmp_path)
    path.unlink()
    assert install(cli, host, force) == 1
    output = capsys.readouterr().out
    assert "恢复原文件" in output
    assert "宿主契约校验失败" in output and "宿主契约校验通过" not in output
    assert "已自动修复" not in output and "已自动刷新" not in output
    assert not path.exists() and before == ownership(tmp_path)
    reports = list((tmp_path / "output/maintenance").glob("host-onboard-smoke-*.json"))
    report = json.loads(max(reports, key=lambda f: f.stat().st_mtime_ns).read_bytes())
    assert report["status"] == "partial"
    assert str(path) in report["targets"][0]["contract_failures"]
    assert cli.run(["doctor", "--host", host, "--json"]) == 1
    checks = json.loads(capsys.readouterr().out)["hosts"][host]["checks"]
    assert not checks["contract"]["ok"]
    assert not checks["contract"]["invalid_surfaces"]["project:CLAUDE.md"]["exists"]


def test_no_silent_rebuild_for_ambiguous_record_or_existing_file(tmp_path):
    m = IntegrationManager(tmp_path)
    m.setup("deepseek-harness")
    target = tmp_path / "AGENTS.local.md"
    key = f"{target}|{m.DSH_AGENTS_BEGIN}"
    record = ownership(tmp_path)[key]
    target.unlink()
    for invalid in (
        {"original_exists": None},
        {"original_exists": 0},
        {"prefix_hex": "0a"},
        {"sha256": "invalid"},
    ):
        save_record(tmp_path, key, {**record, **invalid})
        with pytest.raises(ValueError):
            m.setup("deepseek-harness", force=True)
        assert not target.exists()
    save_record(tmp_path, key, record)
    target.write_bytes(b"# My own rules")
    with pytest.raises(ValueError, match="边界缺失"):
        m.setup("deepseek-harness", force=True)
    assert target.read_bytes() == b"# My own rules"


def test_missing_required_rule_is_not_optional_or_skippable_by_accident(cli, tmp_path):
    m = IntegrationManager(tmp_path)
    m.setup("claude-code")
    path = tmp_path / ".claude/CLAUDE.md"
    path.unlink()
    args = dict(
        integration_manager=m,
        target="claude-code",
        skill_name="fundev",
        skip_skill=False,
        include_user_surfaces=False,
    )
    assert cli._collect_onboard_contract_failures(**args) == [str(path)]
    assert (
        cli._collect_onboard_contract_failures(**args, skip_integrate=True, skip_slash=True) == []
    )


def test_failed_repair_never_reports_success(cli, monkeypatch, capsys):
    monkeypatch.setattr(
        cli,
        "_auto_repair_onboard_target",
        lambda **kw: {"skill": "fixed", "integrate": "failed: conflict"},
    )
    assert install(cli, "claude-code") == 1
    output = capsys.readouterr().out
    assert "自动修复失败" in output and "conflict" in output
    assert "已自动修复" not in output and "宿主契约校验通过" not in output


def test_preserve_later_user_content_and_detect_missing_claude_boundaries(cli, tmp_path, capsys):
    host = "claude-code"
    manager = IntegrationManager(tmp_path)
    manager.setup(host)
    path = tmp_path / "CLAUDE.md"
    changed = b"# Notes\n" + path.read_bytes()
    path.write_bytes(changed)
    manager.setup(host)
    assert path.read_bytes() == changed
    path.unlink()
    with pytest.raises(ValueError, match="恢复原文件"):
        manager.setup(host, force=True)
    damaged = changed.replace(manager.CLAUDE_RULES_BEGIN.encode(), b"").replace(
        manager.CLAUDE_RULES_END.encode(), b""
    )
    path.write_bytes(damaged)
    assert install(cli, host, True) == 1
    assert "宿主契约校验失败" in capsys.readouterr().out
    assert path.read_bytes() == damaged
