"""
Checkout flow - SAFETY-FIRST page object.

Guarantees:
  * `place_order()` DOES NOT EXIST on this class - it cannot be called
    by accident from any test.
  * Tests can proceed from cart -> sign-in wall -> address / payment
    review, but the final "Place your order" button is only ever
    *asserted on*, never clicked.
Gated behind RUN_CHECKOUT_TESTS (requires an authenticated session).
"""
from selenium.webdriver.common.by import By

from pages.base_page import BasePage


class CheckoutPage(BasePage):
    SIGN_IN_WALL = (By.ID, "ap_email")
    ADDRESS_SECTION = (By.CSS_SELECTOR,
                       "#addressChangeLinkId, [data-testid='shipping-address'], "
                       "#shipaddress, h1#address-book-entry-0")
    PAYMENT_SECTION = (By.CSS_SELECTOR, "#payChangeButtonId, #payment-information, "
                                        "[data-testid='payment-method']")
    ORDER_SUMMARY = (By.CSS_SELECTOR, "#subtotals, .order-summary-container, "
                                      "#subtotals-marketplace-table")
    ORDER_TOTAL = (By.CSS_SELECTOR, "#subtotals .grand-total-price, "
                                    "td.a-color-price.a-text-bold, .grand-total-price")
    PLACE_ORDER_BUTTON = (By.CSS_SELECTOR, "input[name='placeYourOrder1'], "
                                           "#placeOrder, #bottomSubmitOrderButtonId input")

    def reached_sign_in_wall(self) -> bool:
        return self.is_visible(self.SIGN_IN_WALL, timeout=10)

    def is_order_review_loaded(self) -> bool:
        self.skip_if_robot_check()
        return self.find_first_present(self.ORDER_SUMMARY, self.ADDRESS_SECTION,
                                       timeout=15) is not None

    def get_order_total_text(self) -> str:
        element = self.find_first_present(self.ORDER_TOTAL, timeout=10)
        return element.get_attribute("textContent").strip() if element else ""

    def place_order_button_present(self) -> bool:
        """Assert-only. The framework NEVER clicks this control."""
        return self.find_first_present(self.PLACE_ORDER_BUTTON, timeout=10) is not None
