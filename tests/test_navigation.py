"""Header / hamburger / footer navigation."""
import allure
import pytest
from selenium.webdriver.common.by import By

from pages.home_page import HomePage


@allure.feature("Navigation")
@pytest.mark.navigation
@pytest.mark.regression
class TestNavigation:

    @allure.title("Cart icon navigates to the cart page")
    def test_cart_icon_navigates_to_cart(self, home_page: HomePage):
        cart = home_page.open_cart()
        cart.wait_loaded()
        assert "cart" in cart.current_url.lower()

    @allure.title("Hamburger ('All') menu opens the side navigation")
    def test_hamburger_menu_opens(self, home_page: HomePage):
        home_page.open_hamburger_menu()
        assert home_page.is_visible((By.ID, "hmenu-content")), "Side menu did not open"

    @allure.title("Account flyout leads towards sign-in")
    def test_account_menu_leads_to_sign_in(self, home_page: HomePage):
        login = home_page.open_sign_in()
        login.skip_if_robot_check()
        assert login.is_loaded() or "signin" in login.current_url or "ap/" in login.current_url

    @allure.title("Logo returns to the home page from another page")
    def test_logo_returns_home(self, home_page: HomePage):
        results = home_page.search("usb cable")
        results.wait_for_results()
        results.click(home_page.LOGO)
        home_page.skip_if_robot_check()
        assert home_page.current_url.rstrip("/").endswith("amazon.com") or \
               "s?k=" not in home_page.current_url
