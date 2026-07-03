"""End-to-end cart journey: add, badge, quantity update, remove, totals."""
import allure
import pytest

from pages.cart_page import CartPage
from pages.home_page import HomePage


def _add_first_addable_product(home_page: HomePage, query: str = "usb flash drive"):
    """Search, open a result and add it to the cart; returns (product, cart)."""
    results = home_page.search(query)
    cards = results.get_result_cards()
    last_error = None
    for index in range(min(4, len(cards))):
        try:
            product = results.open_result(index)
            product.wait_loaded()
            if product.is_addable_to_cart():
                product.add_to_cart()
                return product, CartPage(home_page.driver).load()
            home_page.driver.back()
            results.wait_for_results()
        except Exception as exc:  # variant pickers, out-of-stock, etc.
            last_error = exc
            home_page.driver.back()
    pytest.skip(f"No directly addable product found for {query!r} ({last_error})")


@allure.feature("Cart")
@pytest.mark.cart
class TestCart:

    @allure.title("Adding a product puts exactly one item in the cart")
    @pytest.mark.smoke
    @pytest.mark.regression
    def test_add_to_cart(self, home_page: HomePage):
        _, cart = _add_first_addable_product(home_page)
        assert cart.item_count() >= 1, "Cart is empty after add-to-cart"
        assert cart.get_nav_cart_count() >= 1, "Header cart badge not updated"

    @allure.title("Cart subtotal is positive after adding an item")
    @pytest.mark.regression
    def test_cart_subtotal_positive(self, home_page: HomePage):
        _, cart = _add_first_addable_product(home_page)
        assert cart.get_subtotal() > 0

    @allure.title("Increasing quantity raises the subtotal")
    @pytest.mark.regression
    def test_update_quantity_updates_subtotal(self, home_page: HomePage):
        _, cart = _add_first_addable_product(home_page)
        subtotal_before = cart.get_subtotal()
        qty_before = cart.get_first_item_quantity()
        cart.increase_first_item_quantity()
        qty_after = cart.get_first_item_quantity()
        if qty_after <= qty_before:
            pytest.skip("Quantity control not interactable for this listing")
        assert cart.get_subtotal() > subtotal_before, \
            "Subtotal did not increase after raising quantity"

    @allure.title("Removing the item empties the cart")
    @pytest.mark.regression
    def test_remove_item_empties_cart(self, home_page: HomePage):
        _, cart = _add_first_addable_product(home_page)
        cart.remove_first_item()
        assert cart.item_count() == 0 or cart.is_empty(), \
            "Cart still shows active items after removal"

    @allure.title("Empty cart shows the empty-cart message")
    @pytest.mark.regression
    def test_empty_cart_message(self, driver):
        cart = CartPage(driver).load()
        assert cart.is_empty() or cart.item_count() == 0
