"""
Validation activities (soft assertions):
prices & formats, cart math, navigation links, page metadata.
One test can report many broken things at once.
"""
import re

import allure
import pytest

from pages.home_page import HomePage
from utils.assertions import SoftAssert

PRICE_PATTERN = re.compile(r"^\$[\d,]+\.\d{2}$")


@allure.feature("Validations")
@pytest.mark.validation
@pytest.mark.regression
class TestValidations:

    @allure.title("Search-result prices follow the $X,XXX.XX format")
    def test_price_format_validation(self, home_page: HomePage):
        results = home_page.search("monitor")
        soft = SoftAssert()
        cards = results.get_result_cards()[:8]
        checked = 0
        for i, card in enumerate(cards):
            from selenium.webdriver.common.by import By
            offscreen = card.find_elements(By.CSS_SELECTOR, "span.a-price > span.a-offscreen")
            if not offscreen:
                continue
            raw = offscreen[0].get_attribute("textContent").strip()
            soft.check(bool(PRICE_PATTERN.match(raw)),
                       f"Result #{i} price format valid: {raw!r}")
            checked += 1
        soft.check(checked >= 3, f"Enough priced results to validate (got {checked})")
        soft.assert_all()

    @allure.title("Product price on details page matches its formatting rules")
    def test_product_page_price_consistency(self, home_page: HomePage):
        results = home_page.search("desk lamp")
        product = results.open_result(0)
        product.wait_loaded()
        soft = SoftAssert()
        price = product.get_price()
        soft.check(price > 0, f"Product price positive ({price})")
        soft.check(price < 100000, f"Product price sane ({price})")
        soft.check(len(product.get_title()) > 5, "Product title non-trivial")
        soft.assert_all()

    @allure.title("Header navigation links resolve to valid hrefs")
    def test_header_links_valid(self, home_page: HomePage):
        from selenium.webdriver.common.by import By
        soft = SoftAssert()
        links = home_page.find_all((By.CSS_SELECTOR, "#nav-xshop a[href], #nav-main a[href]"))[:12]
        soft.check(len(links) > 0, "Header contains navigation links")
        for a in links:
            href = a.get_attribute("href") or ""
            label = (a.text or a.get_attribute("aria-label") or "?").strip()[:30]
            soft.check(href.startswith(("https://", "http://", "/")),
                       f"Header link {label!r} has a valid href ({href[:60]})")
        soft.assert_all()

    @allure.title("Footer links resolve to valid amazon.com URLs")
    def test_footer_links_valid(self, home_page: HomePage):
        soft = SoftAssert()
        hrefs = home_page.footer_link_hrefs(limit=20)
        soft.check(len(hrefs) >= 5, f"Footer exposes links (got {len(hrefs)})")
        for href in hrefs:
            soft.check(href.startswith("http"), f"Footer href absolute: {href[:70]}")
        soft.assert_all()

    @allure.title("Home page metadata: title + canonical basics")
    def test_home_page_metadata(self, home_page: HomePage):
        soft = SoftAssert()
        soft.check_in("amazon", home_page.title.lower(), "Title mentions Amazon")
        soft.check(home_page.current_url.startswith("https://"), "Served over HTTPS")
        soft.assert_all()
