"""Browser E2E smoke test against a running instance (set E2E_BASE_URL, e.g. http://127.0.0.1:8000)."""

import json
import os

import pytest

BASE_URL = os.environ.get("E2E_BASE_URL")
pytestmark = pytest.mark.skipif(not BASE_URL, reason="Set E2E_BASE_URL to run browser E2E tests")


def test_visits_e2e():
    from playwright.sync_api import sync_playwright

    with sync_playwright() as p, p.chromium.launch() as browser:
        page = browser.new_page()
        page.goto(BASE_URL, wait_until="networkidle")
        first = json.loads(page.locator("body").inner_text())["visits"]
        page.reload(wait_until="networkidle")
        second = json.loads(page.locator("body").inner_text())["visits"]
    assert second == first + 1
