"""Product details page: title, price, image, availability, bullets."""
import allure
import pytest

from pages.home_page import HomePage


@pytest.fixture
def product_page(home_page: HomePage):
    results = home_page.search("wireless mouse")
    product = results.open_result(0)
    product.wait_loaded()
    return product


@allure.feature("Product Details")
@pytest.mark.product
@pytest.mark.regression
class TestProductDetails:

    @allure.title("Product page shows a non-empty title")
    @pytest.mark.smoke
    def test_product_title_visible(self, product_page):
        assert len(product_page.get_title()) > 5

    @allure.title("Product price is displayed and positive")
    def test_product_price_positive(self, product_page):
        assert product_page.get_price() > 0

    @allure.title("Main product image loads")
    def test_product_image_visible(self, product_page):
        assert product_page.has_main_image()

    @allure.title("Availability / buy-box information is present")
    def test_availability_or_buybox_present(self, product_page):
        availability = product_page.get_availability()
        assert availability or product_page.is_addable_to_cart(), \
            "Neither availability text nor Add-to-Cart present"

    @allure.title("Feature bullets describe the product")
    def test_feature_bullets_present(self, product_page):
        bullets = product_page.get_feature_bullets()
        if not bullets:
            pytest.skip("This listing has no feature-bullet section")
        assert all(len(b) > 3 for b in bullets[:5])
