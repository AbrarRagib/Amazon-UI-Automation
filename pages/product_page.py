"""Product details page: title, price, rating, availability, add to cart."""
from selenium.webdriver.common.by import By

from pages.base_page import BasePage


class ProductPage(BasePage):
    TITLE = (By.ID, "productTitle")
    PRICE = (By.CSS_SELECTOR, "#corePrice_feature_div span.a-offscreen, "
                              "#corePriceDisplay_desktop_feature_div span.a-offscreen, "
                              "span.a-price span.a-offscreen")
    RATING = (By.CSS_SELECTOR, "#acrPopover, span[data-hook='rating-out-of-text']")
    REVIEW_COUNT = (By.ID, "acrCustomerReviewText")
    AVAILABILITY = (By.CSS_SELECTOR, "#availability span")
    ADD_TO_CART = (By.ID, "add-to-cart-button")
    BUY_NOW = (By.ID, "buy-now-button")
    QUANTITY_SELECT = (By.ID, "quantity")
    MAIN_IMAGE = (By.ID, "landingImage")
    FEATURE_BULLETS = (By.CSS_SELECTOR, "#feature-bullets li span.a-list-item")
    ADDED_CONFIRMATION = (By.CSS_SELECTOR,
                          "#NATC_SMART_WAGON_CONF_MSG_SUCCESS, "
                          "#sw-atc-details-single-container, "
                          "h1.a-size-medium-plus, #attachDisplayAddBaseAlert")
    SIDE_SHEET_CLOSE = (By.CSS_SELECTOR, "#attach-close_sideSheet-link, .a-button-close")

    def wait_loaded(self) -> None:
        self.skip_if_robot_check()
        self.dismiss_interstitials()
        self.find_visible(self.TITLE)

    def get_title(self) -> str:
        self.wait_loaded()
        return self.get_text(self.TITLE)

    def get_price(self) -> float:
        element = self.find(self.PRICE)
        return self.parse_price(element.get_attribute("textContent"))

    def get_availability(self) -> str:
        return self.get_text(self.AVAILABILITY) if self.is_visible(self.AVAILABILITY, 6) else ""

    def has_main_image(self) -> bool:
        return self.is_visible(self.MAIN_IMAGE, timeout=8)

    def get_feature_bullets(self) -> list[str]:
        return [b.text.strip() for b in self.find_all(self.FEATURE_BULLETS) if b.text.strip()]

    def is_addable_to_cart(self) -> bool:
        return self.is_visible(self.ADD_TO_CART, timeout=8)

    def add_to_cart(self):
        from pages.cart_page import CartPage
        self.wait_loaded()
        self.click(self.ADD_TO_CART)
        self.skip_if_robot_check()
        # Some variants show a side sheet / confirmation page
        confirmation = self.find_first_present(self.ADDED_CONFIRMATION, timeout=10)
        if confirmation:
            self.log.info("Add-to-cart confirmation shown: %r", confirmation.text[:60])
        return CartPage(self.driver)
