"""Amazon home page: header, search bar, main navigation, footer."""
from selenium.webdriver.common.by import By

from pages.base_page import BasePage
from pages.search_results_page import SearchResultsPage


class HomePage(BasePage):
    LOGO = (By.ID, "nav-logo-sprites")
    SEARCH_BOX = (By.ID, "twotabsearchtextbox")
    SEARCH_BUTTON = (By.ID, "nav-search-submit-button")
    SEARCH_DROPDOWN = (By.ID, "searchDropdownBox")
    CART_ICON = (By.ID, "nav-cart")
    CART_COUNT = (By.ID, "nav-cart-count")
    ACCOUNT_MENU = (By.ID, "nav-link-accountList")
    ORDERS_LINK = (By.ID, "nav-orders")
    HAMBURGER_MENU = (By.ID, "nav-hamburger-menu")
    MAIN_NAV = (By.ID, "nav-main")
    FOOTER = (By.CSS_SELECTOR, "#navFooter, footer")
    FOOTER_LINKS = (By.CSS_SELECTOR, "#navFooter a[href]")
    DEALS_LINK = (By.XPATH, "//a[contains(@href,'deals') or contains(.,\"Today's Deals\")]")

    def load(self) -> "HomePage":
        self.open()
        return self

    def search(self, term: str) -> SearchResultsPage:
        self.log.info("Searching for %r", term)
        self.type(self.SEARCH_BOX, term)
        self.click(self.SEARCH_BUTTON)
        self.skip_if_robot_check()
        return SearchResultsPage(self.driver)

    def search_in_category(self, term: str, category_value: str) -> SearchResultsPage:
        """category_value e.g. 'search-alias=electronics'."""
        self.select_by_value(self.SEARCH_DROPDOWN, category_value)
        return self.search(term)

    def get_cart_count(self) -> int:
        text = self.get_text(self.CART_COUNT)
        return int(text) if text.isdigit() else 0

    def open_cart(self):
        from pages.cart_page import CartPage
        self.click(self.CART_ICON)
        return CartPage(self.driver)

    def open_sign_in(self):
        from pages.login_page import LoginPage
        # Navigating directly is more stable than the hover flyout
        self.click(self.ACCOUNT_MENU)
        return LoginPage(self.driver)

    def open_hamburger_menu(self) -> None:
        self.click(self.HAMBURGER_MENU)
        self.find_visible((By.ID, "hmenu-content"))

    def footer_link_hrefs(self, limit: int = 25) -> list[str]:
        links = self.find_all(self.FOOTER_LINKS)[:limit]
        return [a.get_attribute("href") for a in links if a.get_attribute("href")]
