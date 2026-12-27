"""Exercise the installed Web design API against disposable project files."""

import json

import pytest
from fastapi.testclient import TestClient

from fundev.web import api, design_changes

HEADERS = {"X-Fundev-Key": "design-fixture"}
SELECTION = {
    "product": "dashboard",
    "intent": "operate",
    "screen": "设备列表",
    "audience": "开发人员",
    "reference": "linear.app",
    "palette": "Ocean Blue",
    "font": "SaaS Clean",
    "layout": "Master Detail",
    "style": "Minimalism",
    "density": "compact",
    "radius": 6,
    "overrides": {"primary": "#0D4499"},
}


@pytest.fixture
def client(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    monkeypatch.setenv("FUNDEV_API_KEY", "design-fixture")
    monkeypatch.setenv("FUNDEV_RATE_LIMIT", "0")
    monkeypatch.delenv("FUNDEV_API_PROJECT_ROOTS", raising=False)
    (tmp_path / "fundev.yaml").write_bytes(
        b"name: demo\r\nfrontend: react\r\ncustom: preserve  # untouched\r\n"
    )
    (tmp_path / "output").mkdir()
    (tmp_path / "output/demo-uiux.md").write_text("# Design\n组件库：现有组件\n", encoding="utf-8")
    with TestClient(api.app, headers=HEADERS) as session:
        yield session


def catalog(client):
    response = client.get("/api/design/catalog")
    assert response.status_code == 200, response.text
    return response.json()


def plan(client):
    request = {"revision": catalog(client)["revision"], "selection": SELECTION}
    response = client.post("/api/design/preview", json=request)
    assert response.status_code == 200, response.text
    return {**request, "plan_id": response.json()["id"], "acknowledged": True}


def inputs(root):
    return {p.name: p.read_bytes() for p in [root / "fundev.yaml", *(root / "output").iterdir()]}


def test_no_writes_without_review(client, tmp_path):
    original = inputs(tmp_path)
    data = catalog(client)
    assert len(data["library"]["references"]) >= 9 and data["rules"]
    request = plan(client)
    assert not (tmp_path / ".fundev").exists()
    assert (
        client.post("/api/design/apply", json={**request, "acknowledged": False}).status_code == 409
    )
    changed = {**request, "selection": {**SELECTION, "radius": 15}}
    assert client.post("/api/design/apply", json=changed).status_code == 409
    assert client.get("/api/design/catalog?project_dir=..").status_code == 400
    client.headers.pop("X-Fundev-Key")
    assert not catalog(client)["rules"]
    for action in ("apply", "restore", "import", "preview"):
        assert client.post("/api/design/" + action, json=request).status_code == 401
    assert original == inputs(tmp_path)


def test_apply_bound_files_and_exact_restore(client, tmp_path):
    target = tmp_path / "output/demo-ui-contract.json"
    target.write_text(
        json.dumps({"primary_library": {"name": "Existing"}, "icon_system": "Lucide", "other": [1]})
    )
    original = inputs(tmp_path)
    req = plan(client)
    assert client.post("/api/design/apply", json=req).status_code == 200
    cfg = (tmp_path / "fundev.yaml").read_bytes()
    assert cfg.startswith(original["fundev.yaml"]) and b"linear.app" in cfg
    contract = json.loads(target.read_bytes())
    assert contract["other"] == [1] and contract["primary_library"]["name"] == "Existing"
    assert contract["icon_system"] == "Lucide"
    assert contract["color_palette"]["primary"] == "#0D4499"
    assert "--color-primary: #0D4499;" in contract["design_tokens"]["css_variables"]
    assert not (tmp_path / ".fundev/review-state").exists()
    assert client.post("/api/design/apply", json=req).status_code == 409
    data = catalog(client)
    restore = {"revision": data["revision"], "change_id": req["plan_id"]}
    assert client.post("/api/design/restore", json=restore).status_code == 200
    assert original == inputs(tmp_path)
    assert client.post("/api/design/restore", json=restore).status_code == 409


def test_stale_or_failed_apply_and_restore(client, tmp_path, monkeypatch):
    req = plan(client)
    doc = tmp_path / "output/demo-uiux.md"
    doc.write_text("another author")
    assert client.post("/api/design/apply", json=req).status_code == 409
    req = plan(client)
    original = inputs(tmp_path)
    write = design_changes.atomic_write_bytes

    def interrupt(path, data):
        if path.name.endswith("-ui-contract.json"):
            raise OSError("interrupted")
        return write(path, data)

    monkeypatch.setattr(design_changes, "atomic_write_bytes", interrupt)
    assert client.post("/api/design/apply", json=req).status_code == 409
    assert original == inputs(tmp_path)
    monkeypatch.setattr(design_changes, "atomic_write_bytes", write)
    assert client.post("/api/design/apply", json=req).status_code == 200
    doc.write_text("subsequent edit")
    current = inputs(tmp_path)
    restore = {"revision": catalog(client)["revision"], "change_id": req["plan_id"]}
    assert client.post("/api/design/restore", json=restore).status_code == 409
    assert inputs(tmp_path) == current


def test_import_is_data_only_and_detects_cycles(client, tmp_path):
    original = inputs(tmp_path)

    def parse(text):
        return client.post("/api/design/import", json={"base": SELECTION, "text": text})

    data = {
        "color": {"primary": {"$value": "{brand.blue}"}},
        "brand": {
            "blue": {"$type": "color", "$value": {"colorSpace": "srgb", "components": [0, 0, 1]}}
        },
    }
    mapped = parse(json.dumps(data)).json()
    assert mapped["selection"]["overrides"]["primary"] == "#0000FF"
    assert "brand.blue" in mapped["warnings"]
    for invalid in ("{color.primary}", "{brand.missing}"):
        data["color"]["primary"]["$value"] = invalid
        assert parse(json.dumps(data)).status_code == 422
    assert parse('---\ncolors:\n  primary: "#AB1234"\n---\n# content').status_code == 200
    assert (
        parse(":root { --color-text: #001122; }").json()["selection"]["overrides"]["text"]
        == "#001122"
    )
    assert parse("---\ncolors: &x [*x]\n---").status_code == 422
    assert inputs(tmp_path) == original


def test_no_ui_unavailable_and_preview_rejects_unsafe_fields(client, tmp_path):
    data = catalog(client)
    for update in (
        {"palette": "unknown"},
        {"radius": 100},
        {"overrides": {"text": "#ffffff"}},
        {"screen": "<!-- markdown -->"},
    ):
        r = client.post(
            "/api/design/preview",
            json={"revision": data["revision"], "selection": {**SELECTION, **update}},
        )
        assert r.status_code == 422
    (tmp_path / "fundev.yaml").write_text("name: demo\nfrontend: none\n")
    data = catalog(client)
    assert not data["enabled"]
    assert (
        client.post(
            "/api/design/preview", json={"revision": data["revision"], "selection": SELECTION}
        ).status_code
        == 409
    )
