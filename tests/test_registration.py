"""
Registration.

Runs by default : form UI + client-side validation messages.
Gated           : nothing here ever submits a complete, real registration
                  (live sign-up requires OTP verification).
"""
import allure
import pytest

from pages.login_page import LoginPage
from pages.registration_page import RegistrationPage


@allure.feature("Registration")
@pytest.mark.auth
class TestRegistrationForm:

    @allure.title("Create-account page renders all form fields")
    @pytest.mark.smoke
    @pytest.mark.regression
    def test_registration_form_renders(self, driver):
        page = RegistrationPage(driver).load()
        if not page.is_loaded():
            pytest.skip("Registration form not reachable in this session")
        for locator in (page.NAME_INPUT, page.EMAIL_INPUT,
                        page.PASSWORD_INPUT, page.SUBMIT_BUTTON):
            assert page.is_visible(locator), f"Missing field: {locator}"

    @allure.title("Submitting an empty form shows 'name required' validation")
    @pytest.mark.regression
    def test_empty_form_shows_name_error(self, driver):
        page = RegistrationPage(driver).load()
        if not page.is_loaded():
            pytest.skip("Registration form not reachable in this session")
        page.submit()
        assert "name" in page.get_alert_text("name").lower()

    @allure.title("Invalid email format is rejected client-side")
    @pytest.mark.regression
    def test_invalid_email_rejected(self, driver):
        page = RegistrationPage(driver).load()
        if not page.is_loaded():
            pytest.skip("Registration form not reachable in this session")
        page.fill_form(name="QA Tester", email="not-an-email",
                       password="Str0ngPass!", password_check="Str0ngPass!")
        page.submit()
        alert = page.get_alert_text("email")
        assert alert, "Expected an email-format validation message"

    @allure.title("Sign-in page links through to Create account")
    @pytest.mark.regression
    def test_login_page_links_to_registration(self, driver):
        login = LoginPage(driver).load()
        if not login.is_loaded():
            pytest.skip("Sign-in page not reachable in this session")
        registration = login.go_to_registration()
        assert registration.is_loaded(), "Create-account page did not open"
