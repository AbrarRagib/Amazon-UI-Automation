"""
Checkout - the suite NEVER places a real order.

Runs by default : anonymous checkout attempt correctly hits the sign-in
                  wall (a real, safe assertion on live Amazon).
Gated           : authenticated review-your-order validation
                  (RUN_CHECKOUT_TESTS=true) - asserts the address /
                  payment / order-summary sections and that the
                  'Place your order' button EXISTS. CheckoutPage has no
                  method that can click it.
"""
import allure
import pytest
from selenium.webdriver.common.by import By

from config.config import Config
from pages.checkout_page import CheckoutPage
from pages.home_page import HomePage
from pages.login_page import LoginPage
from tests.conftest import requires_checkout
from tests.test_cart import _add_first_addable_product


@allure.feature("Checkout")
@pytest.mark.checkout
class TestCheckout:

    @allure.title("Anonymous 'Proceed to checkout' hits the sign-in wall")
    @pytest.mark.regression
    def test_guest_checkout_requires_sign_in(self, home_page: HomePage):
        _, cart = _add_first_addable_product(home_page)
        button = cart.find_first_present(cart.PROCEED_TO_CHECKOUT, timeout=10)
        assert button is not None, "Proceed-to-checkout button not found"
        cart.click_element(button)
        checkout = CheckoutPage(home_page.driver)
        checkout.skip_if_robot_check()
        assert checkout.reached_sign_in_wall() or "signin" in checkout.current_url, \
            "Expected authentication wall before checkout"

    @allure.title("Order review shows summary + Place-order button (gated, never clicked)")
    @requires_checkout
    def test_order_review_page_validations(self, driver):
        assert Config.AMAZON_EMAIL and Config.AMAZON_PASSWORD, \
            "Set AMAZON_EMAIL / AMAZON_PASSWORD in .env"
        LoginPage(driver).load().login(Config.AMAZON_EMAIL, Config.AMAZON_PASSWORD)

        home = HomePage(driver).load()
        _, cart = _add_first_addable_product(home)
        button = cart.find_first_present(cart.PROCEED_TO_CHECKOUT, timeout=10)
        cart.click_element(button)

        checkout = CheckoutPage(driver)
        assert checkout.is_order_review_loaded(), "Order review did not load"
        assert checkout.place_order_button_present(), "Place-order button missing"
        total = checkout.get_order_total_text()
        assert "$" in total, f"Order total not shown: {total!r}"
        # HARD STOP: CheckoutPage exposes no way to click Place Order.
        checkout.log.info("Checkout validated up to Place Order - stopping by design.")
