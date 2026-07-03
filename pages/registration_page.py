"""
Create-account page.

Live registration requires OTP verification, so the suite validates the
form UI and client-side error messages but never creates a real account.
"""
from selenium.webdriver.common.by import By

from pages.base_page import BasePage


class RegistrationPage(BasePage):
    NAME_INPUT = (By.ID, "ap_customer_name")
    EMAIL_INPUT = (By.ID, "ap_email")
    PASSWORD_INPUT = (By.ID, "ap_password")
    PASSWORD_CHECK_INPUT = (By.ID, "ap_password_check")
    SUBMIT_BUTTON = (By.ID, "continue")
    NAME_ALERT = (By.CSS_SELECTOR, "#auth-customerName-missing-alert .a-alert-content")
    EMAIL_ALERT = (By.CSS_SELECTOR, "#auth-email-missing-alert .a-alert-content, "
                                    "#auth-email-invalid-email-alert .a-alert-content")
    PASSWORD_ALERT = (By.CSS_SELECTOR, "#auth-password-missing-alert .a-alert-content, "
                                       "#auth-password-invalid-password-alert .a-alert-content")
    PASSWORD_MISMATCH_ALERT = (By.CSS_SELECTOR,
                               "#auth-passwordCheck-missing-alert .a-alert-content, "
                               "#auth-password-mismatch-alert .a-alert-content")

    def load(self) -> "RegistrationPage":
        self.open("ap/register?openid.mode=checkid_setup&openid.ns="
                  "http%3A%2F%2Fspecs.openid.net%2Fauth%2F2.0")
        return self

    def is_loaded(self) -> bool:
        self.skip_if_robot_check()
        return self.is_visible(self.NAME_INPUT, timeout=10)

    def fill_form(self, name: str = "", email: str = "",
                  password: str = "", password_check: str = "") -> None:
        for locator, value in ((self.NAME_INPUT, name), (self.EMAIL_INPUT, email),
                               (self.PASSWORD_INPUT, password),
                               (self.PASSWORD_CHECK_INPUT, password_check)):
            if value:
                self.type(locator, value)

    def submit(self) -> None:
        self.click(self.SUBMIT_BUTTON)
        self.skip_if_robot_check()

    def get_alert_text(self, which: str) -> str:
        locator = {"name": self.NAME_ALERT, "email": self.EMAIL_ALERT,
                   "password": self.PASSWORD_ALERT,
                   "password_check": self.PASSWORD_MISMATCH_ALERT}[which]
        return self.get_text(locator) if self.is_visible(locator, timeout=8) else ""
