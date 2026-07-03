"""
Order confirmation page object - modeled for completeness.

Because the suite never places a real order, this page is only reachable
in a manual / sandboxed session; the object documents what would be
validated (order number, thank-you banner, summary) if it were.
"""
from selenium.webdriver.common.by import By

from pages.base_page import BasePage


class OrderConfirmationPage(BasePage):
    THANK_YOU_BANNER = (By.CSS_SELECTOR, "h1.a-size-medium, "
                                         "[data-testid='order-confirmation-header']")
    ORDER_NUMBER = (By.XPATH, "//*[contains(text(),'Order #') or contains(text(),'order number')]")
    VIEW_ORDER_LINK = (By.PARTIAL_LINK_TEXT, "order")

    def is_confirmed(self) -> bool:
        return self.is_visible(self.THANK_YOU_BANNER, timeout=15)

    def get_order_number_text(self) -> str:
        return self.get_text(self.ORDER_NUMBER) if self.is_visible(self.ORDER_NUMBER, 8) else ""
