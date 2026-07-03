"""Home page smoke: core header elements, title, cart badge."""
import allure
import pytest

from pages.home_page import HomePage


@allure.feature("Home Page")
@pytest.mark.smoke
@pytest.mark.regression
class TestHomePage:

    @allure.title("Home page loads with Amazon in the title")
    def test_home_page_title(self, home_page: HomePage):
        assert "amazon" in home_page.title.lower()

    @allure.title("Logo, search bar and cart icon are visible")
    def test_core_header_elements_visible(self, home_page: HomePage):
        assert home_page.is_visible(home_page.LOGO), "Amazon logo not visible"
        assert home_page.is_visible(home_page.SEARCH_BOX), "Search box not visible"
        assert home_page.is_visible(home_page.CART_ICON), "Cart icon not visible"

    @allure.title("Cart badge starts at 0 for a fresh session")
    def test_cart_badge_starts_empty(self, home_page: HomePage):
        assert home_page.get_cart_count() == 0

    @allure.title("Search box accepts input")
    def test_search_box_accepts_input(self, home_page: HomePage):
        home_page.type(home_page.SEARCH_BOX, "wireless mouse")
        assert home_page.get_attribute(home_page.SEARCH_BOX, "value") == "wireless mouse"
