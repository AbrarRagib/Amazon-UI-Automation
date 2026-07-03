"""Search results: result cards, sorting, and filtering (refinements)."""
from selenium.webdriver.common.by import By
from selenium.webdriver.remote.webelement import WebElement

from pages.base_page import BasePage


class SearchResultsPage(BasePage):
    RESULT_CARDS = (By.CSS_SELECTOR, "div[data-component-type='s-search-result']")
    RESULT_TITLES = (By.CSS_SELECTOR, "div[data-component-type='s-search-result'] h2 span")
    RESULT_INFO_BAR = (By.CSS_SELECTOR, "[data-component-type='s-result-info-bar'], "
                                        "span[data-component-type='s-result-info-bar']")
    NO_RESULTS = (By.XPATH, "//*[contains(text(),'No results for') or contains(text(),'did not match any products')]")
    SORT_DROPDOWN = (By.ID, "s-result-sort-select")
    PRIME_FILTER = (By.XPATH, "//div[@id='primeRefinements']//input[@type='checkbox'] | //span[contains(@class,'a-checkbox')]//input[@name='s-ref-checkbox-p_85/2470955011']")
    BRAND_SECTION = (By.ID, "brandsRefinements")
    RATING_4_UP = (By.CSS_SELECTOR, "#reviewsRefinements a[href*='p_72']")
    PAGINATION_NEXT = (By.CSS_SELECTOR, "a.s-pagination-next")
    PRICE_MIN = (By.CSS_SELECTOR, "input[name='low-price']")
    PRICE_MAX = (By.CSS_SELECTOR, "input[name='high-price']")
    PRICE_GO = (By.CSS_SELECTOR, "#priceRefinements input[type='submit'], form.a-spacing-none input[type='submit']")

    # ---------------- results ---------------- #
    def wait_for_results(self) -> None:
        self.skip_if_robot_check()
        self.dismiss_interstitials()
        self.find(self.RESULT_CARDS)

    def get_result_cards(self) -> list[WebElement]:
        self.wait_for_results()
        return self.find_all(self.RESULT_CARDS)

    def result_count(self) -> int:
        return len(self.get_result_cards())

    def get_result_titles(self, limit: int = 10) -> list[str]:
        self.wait_for_results()
        titles = [t.text.strip() for t in self.find_all(self.RESULT_TITLES) if t.text.strip()]
        return titles[:limit]

    def has_no_results_message(self) -> bool:
        return self.is_visible(self.NO_RESULTS, timeout=8)

    def get_result_prices(self, limit: int = 10) -> list[float]:
        prices = []
        for card in self.get_result_cards():
            if len(prices) >= limit:
                break
            offscreen = card.find_elements(By.CSS_SELECTOR, "span.a-price > span.a-offscreen")
            if offscreen:
                try:
                    prices.append(self.parse_price(offscreen[0].get_attribute("textContent")))
                except ValueError:
                    continue
        return prices

    def open_result(self, index: int = 0):
        from pages.product_page import ProductPage
        cards = self.get_result_cards()
        link = cards[index].find_element(By.CSS_SELECTOR, "h2 a, a.a-link-normal.s-link-style, a.a-link-normal")
        self.click_element(link)
        # Product may open in a new tab
        if len(self.driver.window_handles) > 1:
            self.driver.switch_to.window(self.driver.window_handles[-1])
        return ProductPage(self.driver)

    # ---------------- sorting ---------------- #
    def sort_by(self, value: str) -> None:
        """value: 'price-asc-rank' | 'price-desc-rank' | 'review-rank' | 'date-desc-rank'."""
        self.log.info("Sorting by %s", value)
        self.select_by_value(self.SORT_DROPDOWN, value)
        self.wait_for_results()

    # ---------------- filtering ---------------- #
    def filter_by_brand(self, brand: str) -> bool:
        section = self.find_first_present(self.BRAND_SECTION, timeout=8)
        if not section:
            return False
        options = section.find_elements(By.XPATH, f".//span[normalize-space()='{brand}']/ancestor::a")
        if not options:
            return False
        self.click_element(options[0])
        self.wait_for_results()
        return True

    def filter_by_price_range(self, low: str, high: str) -> bool:
        if not self.is_visible(self.PRICE_MIN, timeout=6):
            return False
        self.type(self.PRICE_MIN, low)
        self.type(self.PRICE_MAX, high)
        self.click(self.PRICE_GO)
        self.wait_for_results()
        return True

    def filter_by_rating_4_up(self) -> bool:
        if not self.is_visible(self.RATING_4_UP, timeout=6):
            return False
        self.click(self.RATING_4_UP)
        self.wait_for_results()
        return True

    def go_to_next_page(self) -> bool:
        if not self.is_visible(self.PAGINATION_NEXT, timeout=6):
            return False
        self.click(self.PAGINATION_NEXT)
        self.wait_for_results()
        return True
