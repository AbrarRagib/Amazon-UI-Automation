"""'Your Account' hub + Login & Security. Gated behind RUN_PROFILE_TESTS."""
from selenium.webdriver.common.by import By

from pages.base_page import BasePage


class ProfilePage(BasePage):
    ACCOUNT_TILES = (By.CSS_SELECTOR, "div[data-card-identifier], .a-box-group a.a-link-normal")
    YOUR_ORDERS_TILE = (By.CSS_SELECTOR, "a[href*='order-history'], div[data-card-identifier='YourOrders']")
    LOGIN_SECURITY_TILE = (By.CSS_SELECTOR, "a[href*='signinprefs'], div[data-card-identifier='SignInAndSecurity']")
    ADDRESSES_TILE = (By.CSS_SELECTOR, "a[href*='address'], div[data-card-identifier='YourAddresses']")
    NAME_FIELD_ROW = (By.XPATH, "//*[contains(text(),'Name')]/ancestor::div[contains(@class,'a-row')]")
    SIGN_OUT_LINK = (By.CSS_SELECTOR, "a[href*='signout'], #nav-item-signout")

    def load(self) -> "ProfilePage":
        self.open("gp/css/homepage.html")
        return self

    def is_loaded(self) -> bool:
        self.skip_if_robot_check()
        return len(self.find_all(self.ACCOUNT_TILES)) > 0

    def open_login_and_security(self) -> None:
        self.click(self.LOGIN_SECURITY_TILE)

    def sign_out(self) -> None:
        self.open("gp/flex/sign-out.html")
