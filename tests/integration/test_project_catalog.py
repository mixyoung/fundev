"""Project setup accepts richer metadata without widening workflow templates."""

import secrets
from pathlib import Path

import pytest
import yaml
from fastapi.testclient import TestClient

from fundev.catalogs import FULL_FRONTEND_TEMPLATE_IDS, HOST_TOOL_ALIASES, HOST_TOOL_IDS
from fundev.cli import FundevCLI
from fundev.config import ConfigManager
from fundev.config.schema_validator import validate_config
from fundev.web.api import app


@pytest.fixture()
def api(tmp_path: Path, monkeypatch: pytest.MonkeyPatch):
    key = secrets.token_hex(24)
    monkeypatch.chdir(tmp_path)
    monkeypatch.setenv("FUNDEV_API_KEY", key)
    monkeypatch.setenv("FUNDEV_RATE_LIMIT", "0")
    monkeypatch.setenv("FUNDEV_API_PROJECT_ROOTS", str(tmp_path))
    with TestClient(app, headers={"X-Fundev-Key": key}) as client:
        yield client


def test_init_and_runtime_have_separate_catalogs(api: TestClient):
    data = api.get("/api/catalogs").json()
    platforms = {row["id"] for row in data["platforms"]}
    assert {"h5", "app", "miniapp", "embedded", "service", "library", "extension"} <= platforms
    assert all(row["description"] for row in data["platforms"])
    assert {item["id"] for item in data["frontends"]} == {
        "react",
        "vue",
        "angular",
        "svelte",
        "none",
    }
    assert {x["id"] for x in data["pipeline_platforms"]} == {
        "web",
        "mobile",
        "wechat",
        "desktop",
        "cli",
    }
    init = {entry["id"]: entry for entry in data["init_frontends"]}
    assert list(init) == list(FULL_FRONTEND_TEMPLATE_IDS)
    assert all(e["description"] and set(e["platforms"]) <= platforms for e in init.values())
    assert {"tauri", "react-vite"} <= {k for k, v in init.items() if "desktop" in v["platforms"]}
    assert "service" in init["none"]["platforms"]
    assert {d["id"] for d in data["domains"]} >= {"", "devtools", "office", "game", "saas"}
    industries = {i["id"]: i["name"] for i in data["industries"]}
    assert list(industries) == list("ABCDEFGHIJKLMNOPQRST")
    assert industries["C"] == "制造业"
    tools = {t["id"]: t for t in data["host_tools"]}
    assert set(tools) == set(HOST_TOOL_IDS)
    assert tools["codex"]["aliases"] == HOST_TOOL_ALIASES["codex"]


def test_web_configuration_roundtrip(api: TestClient, tmp_path: Path):
    payload = dict(
        name="桌面示例",
        platform="desktop",
        frontend="react-vite",
        backend="rust",
        domain="设备接续",
        industry="C",
    )
    assert api.post("/api/init", json=payload).status_code == 200
    assert api.get("/api/config").json().items() >= payload.items()
    assert api.put("/api/config", json={"industry": "I"}).status_code == 200
    raw = yaml.safe_load((tmp_path / "fundev.yaml").read_text(encoding="utf-8"))
    assert raw["industry"] == "I" and raw["domain"] == "设备接续"
    assert not validate_config(raw)
    assert ConfigManager(tmp_path).validate_schema()[0]
    assert api.put("/api/config", json={"industry": "", "domain": "devtools"}).is_success
    assert api.get("/api/config").json()["industry"] == ""


@pytest.mark.parametrize("invalid", ["Z", "A01", "农业", " C ", [], None])
def test_reject_invalid_industry_without_writing(api: TestClient, tmp_path: Path, invalid):
    path = tmp_path / "fundev.yaml"
    assert api.post("/api/init", json={"name": "abc", "industry": invalid}).is_client_error
    assert not path.exists()
    assert api.post("/api/init", json={"name": "abc"}).is_success
    before = path.read_bytes()
    assert api.put("/api/config", json={"industry": invalid}).is_client_error
    assert path.read_bytes() == before


def test_legacy_catalog_does_not_rewrite_on_read(api: TestClient, tmp_path: Path):
    path = tmp_path / "fundev.yaml"
    path.write_text(
        "name: old\nplatform: mobile\nfrontend: vue-vite\ndomain: 自定义\n", encoding="utf8"
    )
    before = path.read_bytes()
    config = api.get("/api/config").json()
    assert config["industry"] == "" and config["domain"] == "自定义"
    assert before == path.read_bytes()
    assert api.put("/api/config", json={"industry": "C"}).is_success
    assert api.get("/api/config").json()["platform"] == "mobile"
    assert api.get("/api/config").json()["frontend"] == "vue-vite"


def test_platform_only_describes_project_without_starting_unsupported_run(api, tmp_path):
    assert api.post(
        "/api/init", json={"name": "demo", "platform": "service", "frontend": "none"}
    ).is_success
    before = (tmp_path / "fundev.yaml").read_bytes()
    response = api.post("/api/workflow/run", json={"phases": ["discovery"], "quality_gate": 94})
    assert response.status_code == 400 and "service" in response.text
    assert (tmp_path / "fundev.yaml").read_bytes() == before
    assert not (tmp_path / "output").exists()


def test_pipeline_does_not_infer_react_from_desktop_containers():
    cli = FundevCLI()
    args = cli.parser.parse_args(["init", "--platform", "app", "--industry", "C"])
    assert (args.platform, args.industry) == ("app", "C")
    with pytest.raises(SystemExit):
        cli.parser.parse_args(["pipeline", "demo", "--platform", "app"])
    assert cli._normalize_pipeline_frontend("react-vite") == "react"
    assert cli._normalize_pipeline_frontend("tauri") == "tauri"


def test_descriptive_frontend_is_not_silently_run_as_react(api, tmp_path):
    payload = {"name": "demo", "platform": "desktop", "frontend": "tauri"}
    assert api.post("/api/init", json=payload).is_success
    path = tmp_path / "fundev.yaml"
    before = path.read_bytes()
    response = api.post("/api/workflow/run", json={"phases": ["discovery"]})
    assert response.status_code == 400 and "tauri" in response.text
    assert path.read_bytes() == before


def test_preserve_unrelated_settings_on_context_update(api, tmp_path):
    path = tmp_path / "fundev.yaml"
    path.write_text(
        "name: legacy\nplatform: mobile\nfrontend: vue-vite\nexternal_tool:\n  mode: local\n",
        encoding="utf-8",
    )
    old = yaml.safe_load(path.read_bytes())
    assert api.put("/api/config", json={"industry": "I", "domain": "本地工具"}).is_success
    assert yaml.safe_load(path.read_bytes()) == {**old, "industry": "I", "domain": "本地工具"}


@pytest.mark.parametrize("value", ["null", ""])
def test_legacy_empty_domain_allows_unrelated_update(api, tmp_path, value):
    path = tmp_path / "fundev.yaml"
    path.write_text(f"name: legacy\ndomain: {value}\n", encoding="utf-8")
    before = path.read_bytes()
    assert api.get("/api/config").json()["domain"] == ""
    assert path.read_bytes() == before
    assert api.put("/api/config", json={"quality_gate": 94}).is_success
    assert yaml.safe_load(path.read_bytes()) == {"name": "legacy", "domain": None, "quality_gate": 94}
    assert api.put("/api/config", json={"domain": None}).is_client_error
