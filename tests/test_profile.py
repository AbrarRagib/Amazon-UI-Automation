"""'Your Account' / profile - gated (requires a logged-in session)."""
import allure
import pytest

from config.config import Config
from pages.login_page import LoginPage
from pages.profile_page import ProfilePage
from tests.conftest import requires_profile


@allure.feature("Profile")
@pytest.mark.profile
@requires_profile
class TestProfile:

    @pytest.fixture
    def logged_in_profile(self, driver) -> ProfilePage:
        assert Config.AMAZON_EMAIL and Config.AMAZON_PASSWORD, \
            "Set AMAZON_EMAIL / AMAZON_PASSWORD in .env"
        LoginPage(driver).load().login(Config.AMAZON_EMAIL, Config.AMAZON_PASSWORD)
        return ProfilePage(driver).load()

    @allure.title("Your Account hub renders its tiles")
    def test_account_hub_loads(self, logged_in_profile: ProfilePage):
        assert logged_in_profile.is_loaded(), "No account tiles rendered"

    @allure.title("Login & Security section is reachable")
    def test_login_and_security_reachable(self, logged_in_profile: ProfilePage):
        logged_in_profile.open_login_and_security()
        logged_in_profile.skip_if_robot_check()
        assert "signinprefs" in logged_in_profile.current_url \
               or "security" in logged_in_profile.title.lower()
