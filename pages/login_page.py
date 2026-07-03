"""
Sign-in page (two-step: email -> password).

The full happy-path login is gated behind RUN_AUTH_TESTS because live
Amazon protects auth with OTP / captcha / device verification.
Negative validation (empty / malformed email alerts) runs for real.
"""
from selenium.webdriver.common.by import By

from pages.base_page import BasePage


class LoginPage(BasePage):
    EMAIL_INPUT = (By.ID, "ap_email")
    EMAIL_INPUT_ALT = (By.ID, "ap_email_login")
    CONTINUE_BUTTON = (By.CSS_SELECTOR, "#continue, input#continue, span#continue input")
    PASSWORD_INPUT = (By.ID, "ap_password")
    SIGN_IN_BUTTON = (By.ID, "signInSubmit")
    CREATE_ACCOUNT_LINK = (By.CSS_SELECTOR, "#createAccountSubmit, a#createAccountSubmit")
    ERROR_ALERT = (By.CSS_SELECTOR, "#auth-error-message-box .a-alert-content, "
                                    "div.a-alert-content")
    INLINE_EMAIL_ALERT = (By.CSS_SELECTOR, "#auth-email-missing-alert .a-alert-content, "
                                           "#auth-email-invalid-claim-alert .a-alert-content")
    FORGOT_PASSWORD = (By.ID, "auth-fpp-link-bottom")
    ACCOUNT_GREETING = (By.ID, "nav-link-accountList-nav-line-1")

    def load(self) -> "LoginPage":
        self.open("ap/signin?openid.pape.max_auth_age=0&openid.return_to="
                  "https%3A%2F%2Fwww.amazon.com%2F&openid.identity="
                  "http%3A%2F%2Fspecs.openid.net%2Fauth%2F2.0%2Fidentifier_select"
                  "&openid.assoc_handle=usflex&openid.mode=checkid_setup"
                  "&openid.claimed_id=http%3A%2F%2Fspecs.openid.net%2Fauth%2F2.0"
                  "%2Fidentifier_select&openid.ns=http%3A%2F%2Fspecs.openid.net"
                  "%2Fauth%2F2.0")
        return self

    def _email_field(self):
        field = self.find_first_present(self.EMAIL_INPUT, self.EMAIL_INPUT_ALT)
        assert field is not None, "Email input not found on sign-in page"
        return field

    def is_loaded(self) -> bool:
        self.skip_if_robot_check()
        return self.find_first_present(self.EMAIL_INPUT, self.EMAIL_INPUT_ALT,
                                       timeout=10) is not None

    def enter_email_and_continue(self, email: str) -> None:
        field = self._email_field()
        field.clear()
        field.send_keys(email)
        self.click(self.CONTINUE_BUTTON)
        self.skip_if_robot_check()

    def get_email_error(self) -> str:
        alert = self.find_first_present(self.INLINE_EMAIL_ALERT, self.ERROR_ALERT, timeout=8)
        return alert.text.strip() if alert else ""

    def login(self, email: str, password: str) -> None:
        """Full login - only exercised when RUN_AUTH_TESTS=true."""
        self.enter_email_and_continue(email)
        self.type(self.PASSWORD_INPUT, password)
        self.click(self.SIGN_IN_BUTTON)
        self.skip_if_robot_check()

    def is_logged_in(self) -> bool:
        if not self.is_visible(self.ACCOUNT_GREETING, timeout=8):
            return False
        greeting = self.get_text(self.ACCOUNT_GREETING).lower()
        return "sign in" not in greeting

    def go_to_registration(self):
        from pages.registration_page import RegistrationPage
        self.click(self.CREATE_ACCOUNT_LINK)
        return RegistrationPage(self.driver)
