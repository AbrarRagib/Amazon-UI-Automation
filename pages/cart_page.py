"""Shopping cart: item list, quantity update, remove, subtotal validation."""
from selenium.webdriver.common.by import By
from selenium.webdriver.remote.webelement import WebElement
from selenium.webdriver.support import expected_conditions as EC

from pages.base_page import BasePage


class CartPage(BasePage):
    ACTIVE_CART = (By.ID, "sc-active-cart")
    CART_ITEMS = (By.CSS_SELECTOR, "div[data-name='Active Items'] div[data-asin], "
                                   "#sc-active-cart div.sc-list-item[data-asin]")
    ITEM_TITLES = (By.CSS_SELECTOR, "#sc-active-cart .sc-product-title, "
                                    "#sc-active-cart span.a-truncate-full")
    ITEM_PRICES = (By.CSS_SELECTOR, "#sc-active-cart .sc-product-price, "
                                    "#sc-active-cart .sc-item-price-block span.a-offscreen")
    SUBTOTAL = (By.CSS_SELECTOR, "#sc-subtotal-amount-activecart span.a-price, "
                                 "#sc-subtotal-amount-activecart")
    SUBTOTAL_COUNT = (By.ID, "sc-subtotal-label-activecart")
    EMPTY_CART_MSG = (By.XPATH, "//*[contains(text(),'Your Amazon Cart is empty') or contains(text(),'Your Shopping Cart is empty')]")
    NAV_CART_COUNT = (By.ID, "nav-cart-count")
    PROCEED_TO_CHECKOUT = (By.CSS_SELECTOR,
                           "input[name='proceedToRetailCheckout'], "
                           "#sc-buy-box-ptc-button input, a#sc-buy-box-ptc-button")
    QTY_INCREASE = (By.CSS_SELECTOR, "button[data-a-selector='increment'], "
                                     "input[data-action='a-stepper-increment']")
    QTY_VALUE = (By.CSS_SELECTOR, "div[data-a-selector='value'], "
                                  "input[name='quantityBox'], span.a-dropdown-prompt")
    DELETE_ITEM = (By.CSS_SELECTOR, "input[value='Delete'], "
                                    "input[data-action='delete'], "
                                    "button[data-a-selector='delete']")

    def load(self) -> "CartPage":
        self.open("gp/cart/view.html")
        self.find(self.ACTIVE_CART)
        return self

    def wait_loaded(self) -> None:
        self.skip_if_robot_check()
        self.find(self.ACTIVE_CART)

    # ---------------- reads ---------------- #
    def get_items(self) -> list[WebElement]:
        self.wait_loaded()
        return [i for i in self.find_all(self.CART_ITEMS) if i.get_attribute("data-asin")]

    def item_count(self) -> int:
        return len(self.get_items())

    def is_empty(self) -> bool:
        return self.is_visible(self.EMPTY_CART_MSG, timeout=6)

    def get_item_titles(self) -> list[str]:
        return [t.text.strip() for t in self.find_all(self.ITEM_TITLES) if t.text.strip()]

    def get_subtotal(self) -> float:
        element = self.find_visible(self.SUBTOTAL)
        return self.parse_price(element.get_attribute("textContent"))

    def get_nav_cart_count(self) -> int:
        text = self.get_text(self.NAV_CART_COUNT)
        return int(text) if text.isdigit() else 0

    def get_first_item_quantity(self) -> int:
        element = self.find_first_present(self.QTY_VALUE, timeout=8)
        if element is None:
            return 0
        raw = (element.get_attribute("value") or element.text or "").strip()
        digits = "".join(ch for ch in raw if ch.isdigit())
        return int(digits) if digits else 0

    # ---------------- actions ---------------- #
    def increase_first_item_quantity(self) -> None:
        before = self.get_first_item_quantity()
        button = self.find_first_present(self.QTY_INCREASE, timeout=8)
        if button is None:
            # Fallback: dropdown-style quantity selector
            self.click((By.CSS_SELECTOR, "span.a-dropdown-prompt"))
            self.click((By.CSS_SELECTOR, "a#quantity_2, li[aria-labelledby='quantity_2'] a"))
        else:
            self.click_element(button)
        self.wait.until(lambda d: self.get_first_item_quantity() != before or True)
        self._wait_for_cart_update()

    def remove_first_item(self) -> None:
        button = self.find_first_present(self.DELETE_ITEM, timeout=8)
        assert button is not None, "Delete control not found in cart"
        self.click_element(button)
        self._wait_for_cart_update()

    def _wait_for_cart_update(self) -> None:
        import time
        time.sleep(1.5)  # cart XHR debounce
        self.wait.until(EC.presence_of_element_located(self.ACTIVE_CART))
