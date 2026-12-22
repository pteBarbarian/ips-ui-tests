import os
from collections.abc import Iterator
from uuid import uuid4

import pytest
from playwright.sync_api import Browser, BrowserContext, Page, expect, sync_playwright

from ui_tests.constants import IPS_ORIGIN, NAVIGATION_TIMEOUT_MS, UI_TIMEOUT_MS
from ui_tests.pages.dashboard_page import DashboardPage


@pytest.fixture(scope="session")
def browser() -> Iterator[Browser]:
    expect.set_options(timeout=UI_TIMEOUT_MS)
    with sync_playwright() as pw:
        browser = pw.chromium.launch(executable_path=os.getenv("IPS_CHROMIUM_EXECUTABLE"))
        try:
            yield browser
        finally:
            browser.close()


@pytest.fixture
def context(browser: Browser) -> Iterator[BrowserContext]:
    # До нажатия «Применить» IPS уже опрашивает помпу. Изолируем и этот первый запрос.
    initial_pump = {"name": "ips_pump_id", "value": f"start-{uuid4().hex}"}
    origin = {"origin": IPS_ORIGIN, "localStorage": [initial_pump]}
    context = browser.new_context(storage_state={"cookies": [], "origins": [origin]})
    try:
        yield context
    finally:
        context.close()


@pytest.fixture
def page(context: BrowserContext) -> Page:
    page = context.new_page()
    page.set_default_timeout(UI_TIMEOUT_MS)
    page.set_default_navigation_timeout(NAVIGATION_TIMEOUT_MS)
    return page


@pytest.fixture
def dashboard(page: Page) -> DashboardPage:
    dashboard = DashboardPage(page)
    dashboard.open()
    return dashboard


@pytest.fixture
def pump_id() -> str:
    return f"ui-{uuid4().hex}"
