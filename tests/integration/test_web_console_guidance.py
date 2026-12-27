"""Web catalog, project configuration and project-scoped host checks."""

import json

import pytest
from fastapi.testclient import TestClient

from fundev.web.api import app
from fundev.workflow_stage_truth import canonical_stage_for_engine_phase


@pytest.fixture
def client(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    monkeypatch.setenv("FUNDEV_API_KEY", "local-fixture-key")
    monkeypatch.delenv("FUNDEV_API_PROJECT_ROOTS", raising=False)
    with TestClient(app) as session:
        yield session


@pytest.mark.parametrize("prefix", ["/api", "/api/v1"])
def test_tasks_and_experts_use_existing_contracts(client, prefix):
    phases = client.get(prefix + "/phases").json()["phases"]
    assert len(phases) == 7
    assert {p["stage"] for p in phases} == {"research", "docs", "quality", "delivery"}
    assert all(p["stage"] == canonical_stage_for_engine_phase(p["id"]) for p in phases)
    assert all("幻影交付" not in p["name"] for p in phases)
    profiles = client.get(prefix + "/experts").json()["experts"]
    assert len(profiles) == 11
    for profile in profiles:
        for field in ("goal", "stages", "focus", "criteria", "handoff", "prompt"):
            assert profile[field]
        assert profile["goal"] in profile["prompt"]
        assert "playbooks/" not in profile["prompt"]
        assert "file_path" not in profile


def test_hosts_use_project_scope_and_do_not_repair_or_discover_machine(
    client, tmp_path, monkeypatch
):
    def unexpected(*args, **kwargs):
        pytest.fail("project overview must not run machine discovery or repairs")

    monkeypatch.setattr("fundev.web.api._detect_host_targets", unexpected)
    monkeypatch.setattr("fundev.web.api.run_host_doctor", unexpected)
    (tmp_path / "AGENTS.md").write_text("shared file", encoding="utf-8")
    assert client.get("/api/hosts/project").json() == {"scope": "unconfigured", "hosts": []}
    manifest = tmp_path / ".fundev" / "install-manifest.json"
    manifest.parent.mkdir(exist_ok=True)
    manifest.write_text(json.dumps({"targets": {"deepseek-harness": {"host": "deepseek-harness"}}}))
    data = client.get("/api/v1/hosts/project").json()
    assert data["scope"] == "manifest"
    assert len(data["hosts"]) == 1
    assert data["hosts"][0]["ready"] is False
    assert "dsh_skill_content" in data["hosts"][0]["missing"]
    assert not (tmp_path / ".dsh").exists()
    (tmp_path / "fundev.yaml").write_text(
        "name: demo\nhost_profile_enforce_selected: true\nhost_profile_targets: [codex]\n"
    )
    data = client.get("/api/hosts/project").json()
    assert data["scope"] == "profile"
    assert [row["id"] for row in data["hosts"]] == ["codex"]
    assert client.get("/api/hosts/project", params={"project_dir": ".."}).status_code == 400


def test_domain_and_language_round_trip_do_not_change_stack_or_threshold(client, tmp_path):
    config = tmp_path / "fundev.yaml"
    config.write_text("name: demo\nfrontend: react-vite\nbackend: rust\nquality_gate: 87\n")
    changes = {"domain": "auth", "language_preferences": ["rust", "typescript"]}
    assert client.put("/api/config", json=changes).status_code == 401
    for selected in (changes, {"domain": "", "language_preferences": []}):
        result = client.put(
            "/api/config", json=selected, headers={"X-Fundev-Key": "local-fixture-key"}
        )
        assert result.status_code == 200
        saved = client.get("/api/config").json()
        assert all(saved[k] == v for k, v in selected.items())
        assert (saved["frontend"], saved["backend"], saved["quality_gate"]) == (
            "react-vite",
            "rust",
            87,
        )
