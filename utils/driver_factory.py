"""
WebDriver factory - Chrome, Firefox and Edge.

Selenium 4.6+ ships Selenium Manager, which downloads the matching
driver binary automatically, so there is no webdriver-manager
dependency and no driver executables in the repo.
"""
from selenium import webdriver
from selenium.webdriver.chrome.options import Options as ChromeOptions
from selenium.webdriver.edge.options import Options as EdgeOptions
from selenium.webdriver.firefox.options import Options as FirefoxOptions

from config.config import Config

# A realistic user agent reduces (does not remove) bot interstitials.
_UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
       "(KHTML, like Gecko) Chrome/126.0.0.0 Safari/537.36")


def _chromium_options(options):
    if Config.HEADLESS:
        options.add_argument("--headless=new")
    options.add_argument(f"--window-size={Config.WINDOW_SIZE}")
    options.add_argument("--disable-gpu")
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-dev-shm-usage")
    options.add_argument("--disable-blink-features=AutomationControlled")
    options.add_argument(f"--user-agent={_UA}")
    options.add_argument("--lang=en-US")
    options.add_experimental_option("excludeSwitches", ["enable-automation"])
    options.add_experimental_option("useAutomationExtension", False)
    return options


def create_driver(browser: str | None = None) -> webdriver.Remote:
    browser = (browser or Config.BROWSER).lower()

    if browser in ("chrome", "chromium"):
        driver = webdriver.Chrome(options=_chromium_options(ChromeOptions()))
    elif browser in ("edge", "msedge"):
        driver = webdriver.Edge(options=_chromium_options(EdgeOptions()))
    elif browser == "firefox":
        options = FirefoxOptions()
        if Config.HEADLESS:
            options.add_argument("-headless")
        options.set_preference("intl.accept_languages", "en-US, en")
        options.set_preference("general.useragent.override", _UA)
        driver = webdriver.Firefox(options=options)
        width, height = (int(x) for x in Config.WINDOW_SIZE.split(","))
        driver.set_window_size(width, height)
    else:
        raise ValueError(f"Unsupported browser: {browser!r} (use chrome | firefox | edge)")

    driver.implicitly_wait(Config.IMPLICIT_WAIT)
    driver.set_page_load_timeout(Config.PAGE_LOAD_TIMEOUT)
    return driver
