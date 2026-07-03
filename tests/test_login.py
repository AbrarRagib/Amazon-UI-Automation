"""
Login / logout.

Runs by default : sign-in page UI + data-driven NEGATIVE cases from CSV
                  (empty / malformed email -> inline validation alerts).
Gated           : the real credential happy path (RUN_AUTH_TESTS=true),
                  because live Amazon protects auth with OTP / captcha.
"""
import allure
import pytest

from config.config import Config
from pages.login_page import LoginPage
from tests.conftest import requires_auth
from utils.data_reader import read_csv

NEGATIVE_LOGIN_DATA = read_csv("login_data.csv")


@allure.feature("Login")
@pytest.mark.auth
class TestLoginPage:

    @allure.title("Sign-in page renders email field and continue button")
    @pytest.mark.smoke
    @pytest.mark.regression
    def test_sign_in_page_renders(self, driver):
        login = LoginPage(driver).load()
        assert login.is_loaded(), "Email input not found"
        assert login.is_visible(login.CONTINUE_BUTTON), "Continue button not found"

    @allure.title("Negative login: {email!r} -> expected alert")
    @pytest.mark.regression
    @pytest.mark.data_driven
    @pytest.mark.parametrize(
        "case", NEGATIVE_LOGIN_DATA,
        ids=[row["case_id"] for row in NEGATIVE_LOGIN_DATA])
    def test_invalid_email_shows_alert(self, driver, case):
        login = LoginPage(driver).load()
        if not login.is_loaded():
            pytest.skip("Sign-in page not reachable in this session")
        login.enter_email_and_continue(case["email"])
        alert = login.get_email_error().lower()
        assert case["expected_error_contains"].lower() in alert, \
            f"[{case['case_id']}] expected {case['expected_error_contains']!r} in {alert!r}"


@allure.feature("Login")
@pytest.mark.auth
class TestLoginHappyPath:

    @allure.title("Valid credentials sign the user in (gated)")
    @requires_auth
    def test_valid_login(self, driver):
        assert Config.AMAZON_EMAIL and Config.AMAZON_PASSWORD, \
            "Set AMAZON_EMAIL / AMAZON_PASSWORD in .env"
        login = LoginPage(driver).load()
        login.login(Config.AMAZON_EMAIL, Config.AMAZON_PASSWORD)
        assert login.is_logged_in(), "Account greeting still shows 'Sign in'"

    @allure.title("Logout returns the user to a signed-out state (gated)")
    @requires_auth
    def test_logout(self, driver):
        from pages.profile_page import ProfilePage
        login = LoginPage(driver).load()
        login.login(Config.AMAZON_EMAIL, Config.AMAZON_PASSWORD)
        assert login.is_logged_in()
        ProfilePage(driver).sign_out()
        assert not login.is_logged_in(), "Still signed in after logout"
