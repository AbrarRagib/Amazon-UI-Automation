"""
Shared fixtures & hooks:

  * --browser / --headed CLI options (mirrors `pytest --browser` UX)
  * fresh WebDriver per test (full isolation)
  * automatic screenshot on failure, embedded in pytest-html
    and attached to the Allure report
  * environment metadata in reports
"""
import os
from pathlib import Path

import allure
import pytest

from config.config import Config
from utils.driver_factory import create_driver
from utils.logger import get_logger

log = get_logger("conftest")


# ---------------------------------------------------------------------- #
# CLI options
# ---------------------------------------------------------------------- #
def pytest_addoption(parser):
    parser.addoption("--browser", action="store", default=None,
                     help="chrome | firefox | edge (overrides BROWSER env)")
    parser.addoption("--headed", action="store_true", default=False,
                     help="Run with a visible browser window")


def pytest_configure(config):
    browser = config.getoption("--browser")
    if browser:
        os.environ["BROWSER"] = browser
        Config.BROWSER = browser.lower()
    if config.getoption("--headed"):
        os.environ["HEADLESS"] = "false"
        Config.HEADLESS = False


# ---------------------------------------------------------------------- #
# Driver fixture
# ---------------------------------------------------------------------- #
@pytest.fixture
def driver(request):
    """A brand-new browser per test = zero cross-test state leakage."""
    driver = create_driver()
    log.info("Started %s (headless=%s)", Config.BROWSER, Config.HEADLESS)
    yield driver
    driver.quit()


@pytest.fixture
def home_page(driver):
    from pages.home_page import HomePage
    return HomePage(driver).load()


# ---------------------------------------------------------------------- #
# Failure screenshots -> pytest-html + Allure
# ---------------------------------------------------------------------- #
@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):
    outcome = yield
    report = outcome.get_result()
    if report.when != "call" or not report.failed:
        return

    driver = item.funcargs.get("driver")
    if driver is None:
        return

    Config.SCREENSHOTS_DIR.mkdir(parents=True, exist_ok=True)
    file_name = f"{item.name}.png".replace("/", "_").replace("[", "_").replace("]", "_")
    path = Config.SCREENSHOTS_DIR / file_name
    try:
        driver.save_screenshot(str(path))
        log.info("Failure screenshot: %s", path)
        allure.attach.file(str(path), name=item.name,
                           attachment_type=allure.attachment_type.PNG)
        # Embed in pytest-html
        extras = getattr(report, "extras", [])
        try:
            from pytest_html import extras as html_extras
            rel = os.path.relpath(path, Config.REPORTS_DIR)
            extras.append(html_extras.image(str(path)))
            report.extras = extras
        except Exception:
            pass
        # Page source is often more useful than pixels for locator bugs
        allure.attach(driver.page_source, name=f"{item.name}-page-source",
                      attachment_type=allure.attachment_type.HTML)
    except Exception as exc:  # never let reporting break the run
        log.warning("Could not capture failure artifacts: %s", exc)


# ---------------------------------------------------------------------- #
# Report metadata
# ---------------------------------------------------------------------- #
def pytest_html_report_title(report):
    report.title = "Amazon UI Automation - Test Report"


@pytest.fixture(scope="session", autouse=True)
def _allure_environment():
    """Write environment.properties so Allure shows run context."""
    yield
    results = Path("reports/allure-results")
    if results.exists():
        (results / "environment.properties").write_text(
            f"BASE_URL={Config.BASE_URL}\n"
            f"BROWSER={Config.BROWSER}\n"
            f"HEADLESS={Config.HEADLESS}\n"
        )


# ---------------------------------------------------------------------- #
# Gate markers for protected live-site flows
# ---------------------------------------------------------------------- #
requires_auth = pytest.mark.skipif(
    not Config.RUN_AUTH_TESTS,
    reason="Gated: set RUN_AUTH_TESTS=true (live auth uses OTP/captcha; "
           "see README 'Auth & Checkout').")

requires_checkout = pytest.mark.skipif(
    not Config.RUN_CHECKOUT_TESTS,
    reason="Gated: set RUN_CHECKOUT_TESTS=true. The suite NEVER places a real order.")

requires_profile = pytest.mark.skipif(
    not Config.RUN_PROFILE_TESTS,
    reason="Gated: set RUN_PROFILE_TESTS=true (requires a logged-in session).")
