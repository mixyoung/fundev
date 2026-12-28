"""Local disposable console smoke. Does not authorize or write any real project."""

import os
import secrets
import socket
import threading
import time
from pathlib import Path

import pytest
import uvicorn
from playwright.sync_api import expect, sync_playwright

from fundev.web.api import app
from tests.unit.test_quality_scope import checker, make_report, put


@pytest.fixture
def quality_console(tmp_path, monkeypatch):
    key = secrets.token_hex(24)
    checker(tmp_path)
    monkeypatch.chdir(tmp_path)
    monkeypatch.setenv("FUNDEV_API_KEY", key)
    monkeypatch.setenv("FUNDEV_API_PROJECT_ROOTS", str(tmp_path))
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        server = uvicorn.Server(uvicorn.Config(app, log_level="error", lifespan="off"))
        worker = threading.Thread(target=server.run, kwargs={"sockets": [sock]}, daemon=True)
        worker.start()
        try:
            deadline = time.monotonic() + 15
            while not server.started and time.monotonic() < deadline:
                time.sleep(0.05)
            assert server.started
            yield f"http://127.0.0.1:{sock.getsockname()[1]}", key
        finally:
            server.should_exit = True
            worker.join(10)
            assert not worker.is_alive()


def test_workspace_quality_panel(quality_console, tmp_path):
    origin, key = quality_console
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        try:
            page = browser.new_page(viewport={"width": 1360, "height": 900})
            page.set_default_timeout(25000)
            page.add_init_script(f"sessionStorage.setItem('fundevSessionKey', '{key}')")
            page.goto(origin)
            page.get_by_text("交付与审查", exact=True).first.click()
            panel = page.get_by_role("region", name="项目质量评分")
            panel.get_by_text("查看质量报告", exact=True).click()
            expect(panel).to_contain_text("还没有质量报告")
            make_report(tmp_path, 81.0)
            make_report(tmp_path, 85.0)
            reload = panel.get_by_text("刷新质量报告", exact=True)
            reload.click()
            expect(panel).to_contain_text("85.0")
            expect(panel).not_to_contain_text("历史结果")
            expect(panel).to_contain_text("未通过")
            expect(panel).to_contain_text("扣 15.00 分")
            expect(panel.locator(".quality-bars span")).to_have_count(2)
            panel.locator(".quality-rows summary").first.focus()
            page.keyboard.press("Enter")
            expect(panel.get_by_text("未覆盖失败分支", exact=True)).to_be_visible()
            captures = os.environ.get("FUNDEV_QUALITY_SCREENSHOTS")
            if captures:
                Path(captures).mkdir(parents=True, exist_ok=True)
                panel.screenshot(path=str(Path(captures) / "desktop.png"))
            page.set_viewport_size({"width": 390, "height": 844})
            assert panel.evaluate("el => el.scrollWidth <= el.clientWidth + 1")
            if captures:
                panel.screenshot(path=str(Path(captures) / "mobile.png"))
            from tests.unit.test_quality_evidence_consistency import save_gate

            save_gate(tmp_path, failed=True)
            reload.click()
            expect(panel.locator(".quality-result strong")).to_have_text("96.0")
            expect(panel.locator(".quality-result b")).to_have_text("未通过")
            expect(panel.locator(".quality-reason")).to_contain_text("分数已达标，独立复审未通过")
            assert panel.evaluate("el => el.scrollWidth <= el.clientWidth + 1")
            if captures:
                panel.screenshot(path=str(Path(captures) / "required-mobile.png"))
            page.set_viewport_size({"width": 1360, "height": 900})
            if captures:
                panel.screenshot(path=str(Path(captures) / "required-desktop.png"))
            put(tmp_path, "src/changed.py", "x = 1")
            reload.click()
            expect(panel).to_contain_text("以下为历史结果")
            expect(panel.locator(".quality-reason")).to_have_count(0)
            if captures:
                panel.screenshot(path=str(Path(captures) / "stale.png"))
            assert not (tmp_path / ".fundev/workflow-state.json").exists()
        finally:
            browser.close()
