import json
from pathlib import Path

import pytest

from fundev.integrations.install_manifest import record_install_manifest
from fundev.project_policy import DSH, change_mode, describe_policy, project_root
from fundev.work_item_identity import start_dsh_work_item

ITEM = "dsh-" + "a" * 20


def install(root):
    record_install_manifest(
        root, host=DSH, family="dsh", scopes={"project": True}, paths=["example"]
    )


def test_new_legacy_and_reinstall(tmp_path: Path):
    assert describe_policy(tmp_path)["mode"] == "off"
    install(tmp_path)
    assert describe_policy(tmp_path)["mode"] == "on_demand"
    change_mode(tmp_path, DSH, "strict")
    install(tmp_path)
    assert describe_policy(tmp_path)["reason"] == "strict_idle"
    change_mode(tmp_path, DSH, "off")
    install(tmp_path)
    assert describe_policy(tmp_path)["mode"] == "off"
    file = tmp_path / ".fundev/install-manifest.json"
    old = json.loads(file.read_text())
    old["targets"][DSH].pop("enforcement")
    file.write_text(json.dumps(old))
    assert describe_policy(tmp_path)["source"] == "legacy_project"
    assert describe_policy(tmp_path)["mode"] == "strict"
    change_mode(tmp_path, DSH, "on_demand")
    before = file.read_bytes()
    change_mode(tmp_path, DSH, "on_demand")
    assert file.read_bytes() == before


def test_nested_and_damaged(tmp_path: Path):
    install(tmp_path)
    sub = tmp_path / "src"
    sub.mkdir()
    assert project_root(sub) == tmp_path
    (sub / ".git").write_text("gitdir: ../other")
    assert project_root(sub) == tmp_path
    for name in ("objects", "refs"):
        (tmp_path / "other" / name).mkdir(parents=True)
    (tmp_path / "other/HEAD").write_text("ref: refs/heads/main")
    assert project_root(sub) == tmp_path
    (tmp_path / "other/gitdir").write_text(str(sub / ".git"))
    assert project_root(sub) == sub
    assert describe_policy(sub)["mode"] == "off"
    file = tmp_path / ".fundev/install-manifest.json"
    file.write_text('{"targets":{"deepseek-harness":')
    with pytest.raises(ValueError):
        change_mode(tmp_path, DSH, "off")
    assert describe_policy(tmp_path)["decision"] == "block"
    assert file.read_text().endswith(":")


def test_active_survives_missing_receipt(tmp_path: Path):
    install(tmp_path)
    start_dsh_work_item(tmp_path, ITEM, flow_variant="standard", session_id="first")
    assert describe_policy(tmp_path, session="other")["decision"] == "block"
    assert describe_policy(tmp_path, session="first")["decision"] == "bound"
    with pytest.raises(ValueError):
        change_mode(tmp_path, DSH, "off")
    (tmp_path / ".fundev/install-manifest.json").unlink()
    assert describe_policy(tmp_path)["lifecycle"] == "active"
    assert describe_policy(tmp_path)["decision"] == "block"


def test_ownership_transfer_is_explicit_and_revokes_old_session(tmp_path):
    from fundev.dsh_operator import operate, request_handoff
    from fundev.integrations.dsh_plugin_bridge import UnownedSessionError, apply_request
    from fundev.review_state import load_workflow_state

    install(tmp_path)
    state = start_dsh_work_item(tmp_path, ITEM, flow_variant="standard", session_id="first")
    args = dict(project=str(tmp_path), mode="standard", op="inspect", item=ITEM)
    request = request_handoff(tmp_path, "second")["request"]
    original = state["revision"]
    preview = operate(tmp_path, "handoff", ITEM, original, request=request)
    assert not preview["confirmed"]
    assert state == load_workflow_state(tmp_path)
    operate(tmp_path, "handoff", ITEM, original, request=request, confirm=True)
    with pytest.raises(ValueError):
        operate(tmp_path, "handoff", ITEM, original, request=request, confirm=True)
    with pytest.raises(UnownedSessionError):
        apply_request({**args, "session": "first"})
    assert apply_request({**args, "session": "second"})["item"] == ITEM
    revision = load_workflow_state(tmp_path)["revision"]
    operate(tmp_path, "cancel", ITEM, revision, confirm=True)
    policy = describe_policy(tmp_path)
    assert (policy["decision"], policy["lifecycle"]) == ("host", "ended")
    assert apply_request({**args, "session": "second"})["code"] == "ended"
    fresh = apply_request(dict(op="start", session="third", mode="standard", project=str(tmp_path)))
    assert fresh["item"] != ITEM
    assert not load_workflow_state(tmp_path)["document_binding_digest"]


def test_cli_json_and_diagnostic_contract(tmp_path, monkeypatch, capsys):
    from fundev.cli import FundevCLI
    from fundev.integrations.dsh_plugin_snapshot import collect_snapshot

    install(tmp_path)
    monkeypatch.chdir(tmp_path)
    cli = FundevCLI()
    for args, mode in [
        (["mode", "strict"], "strict"),
        (["disable"], "off"),
        (["mode", "on-demand"], "on_demand"),
        (["status"], "on_demand"),
    ]:
        assert cli.run(["enforce", *args, "--host", "dsh", "--json"]) == 0
        result = json.loads(capsys.readouterr().out)
        assert result["host"] == DSH and result["mode"] == mode
        assert result["decision"] == collect_snapshot(tmp_path)["policy"]["decision"]
    assert cli.run(["enforce", "status", "--host", DSH, "--json"]) == 0
    assert json.loads(capsys.readouterr().out)["mode"] == "on_demand"


def test_no_policy_writes_outside_scope_and_safe_legacy(tmp_path):
    file = tmp_path / ".fundev/install-manifest.json"
    with pytest.raises(ValueError):
        change_mode(tmp_path, DSH, "strict")
    assert not file.exists()
    record_install_manifest(
        tmp_path, host="codex", family="codex", scopes={"project": True}, paths=["other"]
    )
    original = json.loads(file.read_bytes())["targets"]["codex"]
    assert describe_policy(tmp_path)["decision"] == "host"
    install(tmp_path)
    change_mode(tmp_path, DSH, "strict")
    assert json.loads(file.read_bytes())["targets"]["codex"] == original


def test_successful_handoff_after_spec_and_new_task_after_cancel(tmp_path):
    from fundev.dsh_operator import operate, request_handoff
    from fundev.integrations.dsh_plugin_bridge import apply_request
    from fundev.review_state import load_workflow_state
    from fundev.workflow_guard import save_bound_docs_confirmation
    from tests.unit.test_dsh_plugin_bridge import docs

    (tmp_path / "fundev.yaml").write_text(
        "name: demo\nplatform: cli\nfrontend: none\nbackend: python\n"
    )

    def run(op, session="original", item=""):
        return apply_request(
            dict(project=str(tmp_path), mode="standard", op=op, session=session, item=item)
        )

    item = run("start")["item"]
    docs(tmp_path, item)
    save_bound_docs_confirmation(
        tmp_path, {"status": "confirmed", "actor": "synthetic-test-operator"}
    )
    assert run("spec", item=item)["spec_ready"]
    state = load_workflow_state(tmp_path)
    request = request_handoff(tmp_path, "second")
    operate(tmp_path, "handoff", **request, confirm=True)
    assert run("inspect", "second", item)["spec_ready"]
    assert (
        load_workflow_state(tmp_path)["document_binding_digest"] == state["document_binding_digest"]
    )
    operate(tmp_path, "cancel", item, state["revision"] + 1, confirm=True)
    response = run("start", "other")
    assert response["item"] != item
    assert response["policy"] == "draft"
    assert not response["spec_ready"]


def test_operator_stale_concurrent_transfer(tmp_path):
    from concurrent.futures import ThreadPoolExecutor

    from fundev.dsh_operator import operate, request_handoff
    from fundev.state_store import StateStoreError

    start_dsh_work_item(tmp_path, ITEM, flow_variant="standard", session_id="first")
    tickets = [request_handoff(tmp_path, value) for value in ("second", "third")]

    def take(ticket):
        try:
            return operate(tmp_path, "handoff", **ticket, confirm=True)["confirmed"]
        except (ValueError, StateStoreError):
            return False

    with ThreadPoolExecutor(max_workers=2) as pool:
        assert sum(pool.map(take, tickets)) == 1


def test_other_native_host_retains_its_project_and_rules(tmp_path):
    from fundev.enforcement.native_gate import ToolDeniedError, check_tool

    install(tmp_path)
    record_install_manifest(
        tmp_path, host="codex", family="codex", scopes={"project": True}, paths=["a"]
    )
    check = {"tool_name": "Write", "tool_input": {"file_path": "demo.py"}}
    change_mode(tmp_path, "codex", "strict")
    with pytest.raises(ToolDeniedError):
        check_tool(tmp_path, check, host="codex")
    assert describe_policy(tmp_path)["mode"] == "on_demand"
    change_mode(tmp_path, "codex", "on_demand")
    check_tool(tmp_path, check, host="codex")


def test_terminal_requires_committed_snapshot(tmp_path):
    install(tmp_path)
    start_dsh_work_item(tmp_path, ITEM, flow_variant="standard", session_id="first")
    state = tmp_path / ".fundev/workflow-state.json"
    state.write_text(json.dumps({**json.loads(state.read_bytes()), "status": "completed"}))
    assert describe_policy(tmp_path)["reason"] == "recovery"


def test_disabled_cannot_start_silently(tmp_path):
    from fundev.integrations.dsh_plugin_bridge import apply_request

    install(tmp_path)
    change_mode(tmp_path, DSH, "off")
    result = apply_request(
        dict(project=str(tmp_path), mode="standard", op="start", session="first")
    )
    assert result["code"] == "disabled"
    assert not (tmp_path / ".fundev/workflow-state.json").exists()


def test_uninstall_does_not_remove_live_project_or_plugin(tmp_path, monkeypatch, capsys):
    from fundev.cli import FundevCLI
    from fundev.integrations.dsh_plugin_copy import diagnose

    monkeypatch.chdir(tmp_path)
    cli = FundevCLI()
    args = ["--host", DSH]
    assert cli.run(["install", *args, "--with-dsh-plugin", "--skip-doctor"]) == 0
    capsys.readouterr()
    assert describe_policy(tmp_path)["mode"] == "on_demand"
    start_dsh_work_item(tmp_path, ITEM, flow_variant="standard", session_id="first")
    assert cli.run(["uninstall", *args, "--json"]) == 1
    report = json.loads(capsys.readouterr().out)
    assert report["targets"][0]["removed_paths"] == []
    assert (tmp_path / "AGENTS.local.md").exists()
    assert diagnose(tmp_path)["copy_ok"]


def test_task_ownership_not_granted_by_protocol_or_skill_files(tmp_path):
    from fundev.integrations.dsh_plugin_snapshot import collect_snapshot

    (tmp_path / "AGENTS.local.md").write_text(
        "<!-- BEGIN FUNDEV DSH -->\nold\n<!-- END FUNDEV DSH -->"
    )
    (tmp_path / ".fundev").mkdir()
    (tmp_path / ".fundev/workflow-state.json").write_text(
        json.dumps({"status": "released", "dsh_binding": {"protocol": "dsh-v1"}})
    )
    assert collect_snapshot(tmp_path)["policy"]["decision"] == "host"


def test_trusted_query_in_native_host_never_grants_write(tmp_path):
    from fundev.enforcement.native_gate import ToolDeniedError, check_tool

    record_install_manifest(
        tmp_path, host="codex", family="codex", scopes={"project": True}, paths=["a"]
    )
    change_mode(tmp_path, "codex", "strict")
    check_tool(
        tmp_path, {"tool_name": "Bash", "tool_input": {"command": "git status"}}, host="codex"
    )
    with pytest.raises(ToolDeniedError):
        check_tool(
            tmp_path,
            {"tool_name": "Bash", "tool_input": {"command": "git status > output"}},
            host="codex",
        )


def test_scope_damage_and_stale_owner_need_recovery(tmp_path):
    install(tmp_path)
    file = tmp_path / ".fundev/install-manifest.json"
    original = file.read_bytes()
    receipt = json.loads(original)
    receipt["targets"][DSH]["scopes"]["project"] = "yes"
    file.write_text(json.dumps(receipt))
    assert describe_policy(tmp_path)["reason"] == "recovery"
    file.write_bytes(original)
    state = start_dsh_work_item(tmp_path, ITEM, flow_variant="standard", session_id="one")
    from fundev.dsh_operator import operate, request_handoff

    operate(tmp_path, "handoff", **request_handoff(tmp_path, "two"), confirm=True)
    (tmp_path / ".fundev/workflow-state.json").write_text(json.dumps(state))
    assert describe_policy(tmp_path, session="one")["reason"] == "recovery"


def test_active_child_cannot_be_masked_by_idle_parent(tmp_path):
    child = tmp_path / "nested"
    child.mkdir()
    start_dsh_work_item(child, ITEM, flow_variant="standard", session_id="one")
    install(tmp_path)
    assert project_root(child) == child
    change_mode(tmp_path, DSH, "off")
    assert project_root(child) == child


def test_other_host_terminal_allows_new_dsh_work(tmp_path):
    from fundev.integrations.dsh_plugin_bridge import apply_request
    from fundev.review_state import save_workflow_state
    from fundev.work_item_identity import start_standard_work_item

    install(tmp_path)
    state = start_standard_work_item(tmp_path, "finished-standard")
    save_workflow_state(tmp_path, dict(state, status="completed", current_stage="delivery"))
    assert describe_policy(tmp_path)["lifecycle"] == "ended"
    request = dict(project=str(tmp_path), session="new", mode="standard", op="start")
    assert apply_request(request)["item"].startswith("dsh-")


def test_malformed_configuration_revokes_live_write_grant(tmp_path):
    from fundev.integrations.dsh_plugin_bridge import apply_request

    install(tmp_path)
    start_dsh_work_item(tmp_path, ITEM, flow_variant="standard", session_id="one")
    path = tmp_path / ".fundev/install-manifest.json"
    record = json.loads(path.read_bytes())
    record["targets"][DSH]["enforcement"]["mode"] = "broken"
    path.write_text(json.dumps(record))
    assert describe_policy(tmp_path, session="one")["decision"] == "block"
    with pytest.raises(ValueError, match="绑定无效"):
        apply_request(
            dict(op="inspect", session="one", item=ITEM, project=str(tmp_path), mode="standard")
        )
