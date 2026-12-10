from __future__ import annotations

import pytest

from fundev.workflow_contract import (
    JAM_WORKFLOW_CONTRACT,
    STANDARD_WORKFLOW_CONTRACT,
    RetiredFlowVariantError,
    get_agent_team,
    get_gate_config,
    get_phase_chain,
    get_phase_kinds,
    get_workflow_contract,
)


def test_standard_workflow_contract_exposes_full_pipeline_contract():
    contract = get_workflow_contract("standard")

    assert contract is STANDARD_WORKFLOW_CONTRACT
    assert contract.flow_variant == "standard"
    assert contract.sprint_horizon_minutes == 240
    assert get_phase_chain("standard") == (
        "research",
        "docs",
        "docs_confirm",
        "spec",
        "frontend",
        "preview_confirm",
        "backend",
        "quality",
        "delivery",
    )
    assert get_gate_config("standard") == {
        "docs_confirm": True,
        "preview_confirm": True,
        "quality": True,
    }
    assert get_phase_kinds("standard")["docs_confirm"] == "gate"
    assert get_phase_kinds("standard")["preview_confirm"] == "gate"
    assert get_phase_kinds("standard")["backend"] == "work"
    assert get_phase_kinds("standard")["quality"] == "work_gate"
    assert get_phase_kinds("standard")["delivery"] == "work"
    assert [agent.key for agent in get_agent_team("standard")] == [
        "researcher",
        "pm",
        "architect",
        "uiux",
        "builder",
        "qa",
    ]
    assert any("预览确认门必须保留" in item for item in contract.quality_floor)


def test_jam_workflow_contract_exposes_competition_fast_path():
    contract = get_workflow_contract("jam")

    assert contract is JAM_WORKFLOW_CONTRACT
    assert contract.flow_variant == "jam"
    assert contract.sprint_horizon_minutes == 30
    assert get_phase_chain("jam") == (
        "research",
        "docs",
        "docs_confirm",
        "spec",
        "build_fullstack",
        "polish",
        "quality",
        "delivery",
    )
    assert get_gate_config("jam") == {
        "docs_confirm": True,
        "preview_confirm": False,
        "quality": True,
    }
    assert [agent.key for agent in get_agent_team("jam")] == [
        "rapid_researcher",
        "sprint_pm",
        "fullstack_builder",
        "visual_polish",
        "qa",
    ]
    assert "3 秒内必须让评委看懂主题和亮点" in contract.quality_floor[0]
    assert "30 秒内必须能完整走完一条主演示路径" in contract.quality_floor[1]
    assert "wow 点" in contract.quality_floor[2]
    assert "3 秒第一印象" in contract.judge_checklist[0]
    assert "30 秒主演示路径" in contract.judge_checklist[1]


@pytest.mark.parametrize("invalid", ["unknown-variant", " UNKNOWN-VARIANT ", "anything-else"])
def test_invalid_flow_is_rejected_instead_of_selecting_a_contract(invalid):
    for resolve in (get_workflow_contract, get_gate_config, get_phase_chain):
        with pytest.raises(RetiredFlowVariantError) as caught:
            resolve(invalid)
        assert caught.value.code == "retired_flow_variant"
        assert caught.value.source == ".fundev/workflow-state.json"
        assert caught.value.field == "flow_variant"
        assert (
            caught.value.local_message
            == f'不支持的 flow_variant 值："{invalid}"；允许值：{{standard, jam}}。'
        )
        assert invalid not in str(caught.value)
        assert (
            caught.value.to_dict()["message"]
            == "不支持的 flow_variant 值；允许值：{standard, jam}。"
        )


def test_absent_variant_defaults_to_standard_contract():
    assert get_workflow_contract() is STANDARD_WORKFLOW_CONTRACT
    assert get_workflow_contract("") is STANDARD_WORKFLOW_CONTRACT
