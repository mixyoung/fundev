import asyncio
import json
from threading import Event, get_ident
from unittest.mock import Mock

import pytest
from fastapi.testclient import TestClient

from fundev.review_state import save_docs_confirmation
from fundev.reviewers.source_inventory import SourceInventory, scan_cancellation
from fundev.web import api
from fundev.web.inspection import inspect_release, saved_reports
from fundev.web.local_session import local_session
from fundev.web.rate_limit import RateLimitMiddleware
from fundev.workflow_guard import collect_docs_artifact_binding

ORIGIN = "http://127.0.0.1:18180"


def test_console_assets_and_health_probes_cannot_starve_workflow_reads(monkeypatch):
    from fastapi import FastAPI

    monkeypatch.setenv("FUNDEV_RATE_LIMIT", "2")
    app = FastAPI()
    app.add_middleware(RateLimitMiddleware)

    @app.get("/{path:path}")
    def ok(path: str):
        return {"path": path}

    with TestClient(app) as client:
        for _ in range(4):
            assert client.get("/").status_code == 200
            assert client.get("/assets/chunk.js").status_code == 200
        assert client.get("/api/health").status_code == 200
        assert client.get("/health").status_code == 200
        assert client.get("/api/v1/health").status_code == 429
        assert client.get("/api/workflow/runs").status_code == 200
        assert client.get("/api/workflow/summary").status_code == 200
        blocked = client.get("/api/config")
        assert blocked.status_code == 429
        assert int(blocked.headers["retry-after"]) > 0


@pytest.fixture
def console(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    monkeypatch.delenv("FUNDEV_API_KEY", raising=False)
    monkeypatch.delenv("FUNDEV_API_PROJECT_ROOTS", raising=False)
    monkeypatch.setenv("FUNDEV_RATE_LIMIT", "0")
    local_session.stop()
    try:
        with TestClient(api.app, base_url=ORIGIN, client=("127.0.0.1", 50000)) as client:
            yield client
    finally:
        local_session.stop()


def test_local_pairing_is_one_use_and_never_overrides_explicit_key(console, monkeypatch):
    assert not local_session.start("0.0.0.0", 18180)
    ticket = local_session.start("127.0.0.1", 18180).split("#pair=")[1]
    headers = {"Origin": ORIGIN, "X-Fundev-Pair": ticket}
    url = "/api/session/pair"
    assert (
        console.post(url, headers={**headers, "Origin": "http://localhost:3000"}).status_code == 401
    )
    assert console.post(url, headers={**headers, "Host": "localhost:18180"}).status_code == 401
    assert console.post(url, headers={"Origin": ORIGIN}).status_code == 401
    response = console.post(url, headers=headers)
    assert response.headers["cache-control"] == "no-store"
    auth = {"X-Fundev-Key": response.json()["key"]}
    assert console.post(url, headers=headers).status_code == 401
    assert not console.get("/api/health").json()["authorized"]
    assert console.get("/api/health", headers=auth).json()["authorized"]
    assert console.post("/api/workflow/run", json={}).status_code == 401
    assert console.post("/api/workflow/run", headers=auth, json={}).status_code == 404
    monkeypatch.setenv("FUNDEV_API_KEY", "only-the-configured-key")
    assert not local_session.start("127.0.0.1", 18180)
    assert not console.get("/api/health", headers=auth).json()["authorized"]


def test_pairing_deadline_and_remote_client(console, monkeypatch):
    ticket = local_session.start("127.0.0.1", 18180).split("#pair=")[1]
    headers = {"Origin": ORIGIN, "X-Fundev-Pair": ticket}
    remote = TestClient(api.app, base_url=ORIGIN, client=("192.0.2.1", 1111))
    assert remote.post("/api/session/pair", headers=headers).status_code == 401
    monkeypatch.setattr(local_session, "_expires", 0.0)
    assert console.post("/api/session/pair", headers=headers).status_code == 401


def _prepare_host_project(tmp_path):
    (tmp_path / "fundev.yaml").write_text(
        "name: demo\nfrontend: react\nquality_gate: 80  # preserve this setting\n", encoding="utf-8"
    )
    out = tmp_path / "output"
    out.mkdir()
    for kind in ("research", "prd", "architecture", "uiux"):
        (out / f"demo-{kind}.md").write_text("# " + kind, encoding="utf-8")
    change = tmp_path / ".fundev" / "changes" / "demo-change"
    change.mkdir(parents=True)
    for part in ("proposal", "tasks"):
        (change / f"{part}.md").write_text("# " + part, encoding="utf-8")
    save_docs_confirmation(
        tmp_path,
        {
            "status": "confirmed",
            "actor": "test",
            "artifact_binding": collect_docs_artifact_binding(tmp_path),
        },
    )


@pytest.mark.parametrize("prefix", ["/api", "/api/v1"])
def test_rejected_start_does_not_write_config_or_create_run(console, tmp_path, monkeypatch, prefix):
    _prepare_host_project(tmp_path)
    monkeypatch.setenv("FUNDEV_API_KEY", "fixture-key")
    console.headers.update({"X-Fundev-Key": "fixture-key"})
    config = tmp_path / "fundev.yaml"
    original = config.read_bytes()
    for phase, status in (("qa", 409), ("invalid-phase", 400)):
        result = console.post(
            prefix + "/workflow/run",
            json={"phases": [phase], "quality_gate": 81, "language_preferences": ["rust"]},
        )
        assert result.status_code == status
        if status == 409:
            assert result.json()["detail"]["gate"] == "preview_confirmation"
        assert config.read_bytes() == original
        assert not (tmp_path / ".fundev" / "runs").exists()


def test_host_progress_and_bound_documents_without_web_run(console, tmp_path, monkeypatch):
    _prepare_host_project(tmp_path)
    assert console.get("/api/workflow/runs?compact=true").json()["count"] == 0
    summary = console.get("/api/workflow/summary").json()["pipeline_summary"]
    assert summary["current_stage_canonical_id"] == "frontend"
    assert sum(s["status"] == "completed" for s in summary["stages"]) == 4
    assert not (tmp_path / ".fundev" / "runs").exists()
    path = "/api/workflow/document"
    assert console.get(path, params={"name": "demo-prd.md"}).status_code == 401
    monkeypatch.setenv("FUNDEV_API_KEY", "fixture-key")
    console.headers.update({"X-Fundev-Key": "fixture-key"})
    assert console.get(path, params={"name": "demo-prd.md"}).json()["body"] == "# prd"
    assert console.get(path, params={"name": "../demo-prd.md"}).status_code == 400
    (tmp_path / "output" / "other-prd.md").write_text("# unrelated", encoding="utf-8")
    assert console.get(path, params={"name": "other-prd.md"}).status_code == 404
    assert console.get("/api/workflow/summary", params={"project_dir": ".."}).status_code == 400


def test_historical_read_is_non_mutating_and_compact_list_skips_scans(
    console, tmp_path, monkeypatch
):
    folder = tmp_path / ".fundev" / "runs"
    folder.mkdir(parents=True)
    path = folder / "demo.json"
    path.write_text(
        json.dumps({"run_id": "demo", "project_dir": str(tmp_path), "status": "completed"})
    )
    before = path.read_bytes(), path.stat().st_mtime_ns
    detect = Mock(return_value={"stages": []})
    monkeypatch.setattr(api, "_detect_pipeline_summary", detect)
    assert console.get("/api/workflow/runs?compact=true").json()["count"] == 1
    detect.assert_not_called()
    assert console.get("/api/workflow/status/demo").status_code == 200
    assert before == (path.read_bytes(), path.stat().st_mtime_ns)


def test_snapshot_only_returns_matching_metadata(tmp_path, monkeypatch):
    def unexpected(*args, **kwargs):
        pytest.fail("snapshot must not trigger a release inspection")

    monkeypatch.setattr(api.ReleaseReadinessEvaluator, "evaluate", unexpected)
    monkeypatch.setattr(api.ProofPackBuilder, "build", unexpected)
    assert saved_reports(tmp_path) == {"reports": []}
    assert not (tmp_path / "output").exists()
    target = api.ReleaseReadinessEvaluator(tmp_path, persist_artifacts=False)
    out = tmp_path / "output"
    out.mkdir()
    path = out / f"{target.project_name}-release-readiness.json"
    data = {"project_name": target.project_name, "generated_at": "2026-12-25", "passed": True}
    path.write_text(json.dumps({**data, "target_version": "stale"}))
    assert not saved_reports(tmp_path)["reports"]
    path.write_text(json.dumps({**data, "target_version": target.target_version}))
    assert saved_reports(tmp_path)["reports"] == [{"name": path.name, "generated_at": "2026-12-25"}]


@pytest.mark.asyncio
@pytest.mark.parametrize("kind", ["readiness", "proof-pack"])
async def test_health_stays_responsive_and_repeated_scans_are_bounded(tmp_path, kind, monkeypatch):
    started = Event()
    release = Event()
    loop = asyncio.get_running_loop()
    main_thread = get_ident()

    def slow(*args, **kwargs):
        assert get_ident() != main_thread
        started.set()
        assert release.wait(5)
        return Mock(to_dict=lambda: {"summary": {}})

    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr(api.ReleaseReadinessEvaluator, "evaluate", slow)
    monkeypatch.setattr(api.ProofPackBuilder, "build", slow)
    request = Mock(headers={})
    coroutine = (
        api.get_release_readiness() if kind == "readiness" else api.get_release_proof_pack(None)
    )
    task = loop.create_task(coroutine)
    try:
        assert await asyncio.to_thread(started.wait, 3)
        assert (await asyncio.wait_for(api.health_check(request), 1))["status"] == "healthy"
        with pytest.raises(api.HTTPException) as error:
            await inspect_release(tmp_path.resolve(), kind, lambda: {}, None)
        assert error.value.status_code == 409
    finally:
        release.set()
        await task


@pytest.mark.asyncio
async def test_disconnect_stops_inventory_and_releases_slot(tmp_path):
    class Disconnected:
        async def is_disconnected(self):
            return True

    def scan():
        assert scan_cancellation.get().wait(3)
        _ = SourceInventory(tmp_path).files
        pytest.fail("cancelled inspection returned a partial inventory")

    with pytest.raises(api.HTTPException) as error:
        await inspect_release(tmp_path, "readiness", scan, Disconnected())
    assert error.value.status_code == 499
    assert await inspect_release(tmp_path, "readiness", lambda: {"ok": True}, None) == {"ok": True}
