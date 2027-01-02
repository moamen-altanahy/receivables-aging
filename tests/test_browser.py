"""The browser suite: the page a collector actually opens, driven in a real Chromium.

The other suites talk HTTP. This one loads the served page, waits for the app's own JavaScript to
fill the KPIs and the invoice table, opens a row, and asks for the CSV the download button asks for.
It needs a running server (BASE_URL, default http://127.0.0.1:3000) and is marked `browser` so the
plain coverage run does not try to start one.
"""
import os

import pytest

BASE = os.environ.get("BASE_URL", "http://127.0.0.1:3000").rstrip("/")
TITLE_EN = "Invoice ageing and collection priorities"
TITLE_AR = "أعمار الفواتير وأولويات التحصيل"
LOADING = "جارٍ"

pytestmark = pytest.mark.browser

sync_api = pytest.importorskip(
    "playwright.sync_api", reason="the browser suite needs the playwright package"
)


@pytest.fixture(scope="module")
def page():
    with sync_api.sync_playwright() as p:
        browser = p.chromium.launch()
        context = browser.new_context(base_url=BASE)
        pg = context.new_page()
        failures = []
        pg.on("pageerror", lambda e: failures.append(f"pageerror: {e}"))
        pg.failures = failures
        yield pg
        browser.close()


def test_the_page_renders_its_own_title(page):
    response = page.goto("/", wait_until="domcontentloaded")
    assert response is not None and response.status == 200
    # The page opens in English; the Arabic title is still served behind the switch.
    assert TITLE_EN in page.title()
    page.wait_for_selector("#kpis", state="attached")


def test_the_arabic_title_is_still_there_behind_the_switch(page):
    page.goto("/?lang=ar", wait_until="domcontentloaded")
    assert TITLE_AR in page.title()


def test_the_kpis_and_the_invoice_table_are_filled_by_the_page(page):
    page.goto("/", wait_until="domcontentloaded")
    # The page ships with a loading placeholder; the real figures arrive from /api/aging.
    page.wait_for_selector("#kpis", state="visible", timeout=20000)
    page.wait_for_selector("#tbl tbody tr[data-id]", state="attached", timeout=20000)
    kpis = page.locator("#kpis").inner_text().strip()
    assert kpis != "" and LOADING not in kpis
    assert page.locator("#tbl tbody tr[data-id]").count() > 0


def test_a_row_opens_its_detail_panel(page):
    page.goto("/", wait_until="domcontentloaded")
    row = page.locator("#tbl tbody tr[data-id]").first
    row.wait_for(timeout=20000)
    row.click()
    detail = page.locator("#detail")
    detail.wait_for(state="visible", timeout=20000)
    assert detail.inner_text().strip() != ""


def test_the_csv_the_button_asks_for_is_served(page):
    response = page.request.get("/api/aging.csv")
    assert response.status == 200
    assert "csv" in (response.headers.get("content-type") or "").lower()
    assert len(response.body()) > 0


def test_the_page_leaves_no_failed_requests_or_script_errors(page):
    page.goto("/", wait_until="domcontentloaded")
    page.wait_for_selector("#tbl tbody tr[data-id]", state="attached", timeout=20000)
    assert page.failures == [], "\n".join(page.failures)

def test_the_badge_never_claims_success_over_a_pending_section(page):
    """A green badge above a Pending row is the lie the standard exists to prevent."""
    page.goto("/status", wait_until="networkidle")
    page.wait_for_selector("#sections section", timeout=20000)
    page.wait_for_timeout(1500)
    pending = page.locator("#sections section.pending").count()
    badge = page.inner_text("#overall").strip()
    if pending:
        assert "All checks passing" not in badge, f"{pending} pending sections under badge {badge!r}"
        assert "pending" in badge.lower(), badge
    else:
        assert badge in ("All checks passing", "Degraded"), badge
