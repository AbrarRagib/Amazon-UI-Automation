"""
BasePage - shared behaviour for every page object.

Explicit waits everywhere (no sleeps, no implicit waits), safe click
with JS fallback, popup/interstitial handling, and detection of
Amazon's anti-bot page so tests skip honestly instead of failing
with misleading locator errors.
"""
import time

import pytest
from selenium.common.exceptions import (
    ElementClickInterceptedException,
    NoSuchElementException,
    StaleElementReferenceException,
    TimeoutException,
)
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.remote.webdriver import WebDriver
from selenium.webdriver.remote.webelement import WebElement
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.select import Select
from selenium.webdriver.support.ui import WebDriverWait

from config.config import Config
from utils.logger import get_logger


class BasePage:
    def __init__(self, driver: WebDriver):
        self.driver = driver
        self.wait = WebDriverWait(driver, Config.EXPLICIT_WAIT)
        self.log = get_logger(self.__class__.__name__)

    # ------------------------------------------------------------------ #
    # Navigation
    # ------------------------------------------------------------------ #
    def open(self, path: str = "") -> None:
        url = f"{Config.BASE_URL}/{path.lstrip('/')}" if path else Config.BASE_URL
        self.log.info("Opening %s", url)
        self.driver.get(url)
        self.skip_if_robot_check()
        self.dismiss_interstitials()

    @property
    def title(self) -> str:
        return self.driver.title

    @property
    def current_url(self) -> str:
        return self.driver.current_url

    # ------------------------------------------------------------------ #
    # Waits / finders
    # ------------------------------------------------------------------ #
    def find(self, locator: tuple[str, str]) -> WebElement:
        return self.wait.until(EC.presence_of_element_located(locator))

    def find_visible(self, locator: tuple[str, str]) -> WebElement:
        return self.wait.until(EC.visibility_of_element_located(locator))

    def find_all(self, locator: tuple[str, str]) -> list[WebElement]:
        try:
            self.wait.until(EC.presence_of_all_elements_located(locator))
        except TimeoutException:
            return []
        return self.driver.find_elements(*locator)

    def find_first_present(self, *locators: tuple[str, str],
                           timeout: int | None = None) -> WebElement | None:
        """Try several locators (resilience against A/B-tested layouts)."""
        end = time.time() + (timeout or Config.EXPLICIT_WAIT)
        while time.time() < end:
            for locator in locators:
                elements = self.driver.find_elements(*locator)
                if elements and elements[0].is_displayed():
                    return elements[0]
            time.sleep(0.25)
        return None

    def is_visible(self, locator: tuple[str, str], timeout: int = 5) -> bool:
        try:
            WebDriverWait(self.driver, timeout).until(
                EC.visibility_of_element_located(locator))
            return True
        except TimeoutException:
            return False

    def wait_until_gone(self, locator: tuple[str, str], timeout: int = 10) -> None:
        try:
            WebDriverWait(self.driver, timeout).until(
                EC.invisibility_of_element_located(locator))
        except TimeoutException:
            pass

    # ------------------------------------------------------------------ #
    # Actions
    # ------------------------------------------------------------------ #
    def click(self, locator: tuple[str, str]) -> None:
        for attempt in range(3):
            try:
                element = self.wait.until(EC.element_to_be_clickable(locator))
                self.scroll_into_view(element)
                element.click()
                return
            except (ElementClickInterceptedException, StaleElementReferenceException):
                self.log.warning("Click retry %d on %s", attempt + 1, locator)
                time.sleep(0.5)
        # Last resort - JS click (overlay/sticky-header interception)
        element = self.find(locator)
        self.driver.execute_script("arguments[0].click();", element)

    def click_element(self, element: WebElement) -> None:
        try:
            self.scroll_into_view(element)
            element.click()
        except (ElementClickInterceptedException, StaleElementReferenceException):
            self.driver.execute_script("arguments[0].click();", element)

    def type(self, locator: tuple[str, str], text: str, clear: bool = True,
             submit: bool = False) -> None:
        element = self.find_visible(locator)
        if clear:
            element.clear()
        element.send_keys(text)
        if submit:
            element.send_keys(Keys.ENTER)

    def select_by_value(self, locator: tuple[str, str], value: str) -> None:
        Select(self.find_visible(locator)).select_by_value(value)

    def get_text(self, locator: tuple[str, str]) -> str:
        return self.find_visible(locator).text.strip()

    def get_attribute(self, locator: tuple[str, str], name: str) -> str | None:
        return self.find(locator).get_attribute(name)

    def scroll_into_view(self, element: WebElement) -> None:
        self.driver.execute_script(
            "arguments[0].scrollIntoView({block: 'center'});", element)

    def hover(self, locator: tuple[str, str]) -> None:
        from selenium.webdriver import ActionChains
        ActionChains(self.driver).move_to_element(self.find_visible(locator)).perform()

    # ------------------------------------------------------------------ #
    # Amazon-specific: interstitials & anti-bot handling
    # ------------------------------------------------------------------ #
    _ROBOT_MARKERS = (
        "type the characters you see",
        "enter the characters you see",
        "sorry, we just need to make sure you're not a robot",
        "to discuss automated access",
    )
    _CONTINUE_SHOPPING = (By.XPATH, "//button[normalize-space()='Continue shopping']")
    _DISMISS_LOCATION = (By.CSS_SELECTOR, "input[data-action-type='DISMISS']")

    def is_robot_check(self) -> bool:
        try:
            source = self.driver.page_source.lower()
        except Exception:
            return False
        return any(marker in source for marker in self._ROBOT_MARKERS)

    def skip_if_robot_check(self) -> None:
        """
        Never bypass or solve a captcha. If Amazon serves its anti-bot
        page, skip transparently - a real-site limitation, not a bug.
        """
        if self.is_robot_check():
            self.log.warning("Amazon served its anti-bot page - skipping test.")
            pytest.skip("Amazon anti-bot / captcha interstitial encountered "
                        "(never bypassed by this suite).")

    def dismiss_interstitials(self) -> None:
        """Close 'Continue shopping' and delivery-location popups if shown."""
        for locator in (self._CONTINUE_SHOPPING, self._DISMISS_LOCATION):
            elements = self.driver.find_elements(*locator)
            if elements and elements[0].is_displayed():
                self.click_element(elements[0])
                self.log.info("Dismissed interstitial: %s", locator)
                time.sleep(0.5)

    # ------------------------------------------------------------------ #
    # Helpers
    # ------------------------------------------------------------------ #
    @staticmethod
    def parse_price(text: str) -> float:
        """'$1,299.99' / '$59.99 with 20 percent savings' -> 1299.99 / 59.99"""
        import re
        match = re.search(r"\$?\s*([\d,]+(?:\.\d{1,2})?)", text)
        if not match:
            raise ValueError(f"No price found in {text!r}")
        return float(match.group(1).replace(",", ""))

    def take_screenshot(self, name: str) -> str:
        path = Config.SCREENSHOTS_DIR / f"{name}_{int(time.time())}.png"
        self.driver.save_screenshot(str(path))
        self.log.info("Screenshot saved: %s", path)
        return str(path)
