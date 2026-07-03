"""Sorting and refinement filters on search results."""
import allure
import pytest

from pages.home_page import HomePage


@allure.feature("Filter & Sort")
@pytest.mark.filter_sort
@pytest.mark.regression
class TestSortAndFilter:

    @allure.title("Sort by price low->high yields non-decreasing prices")
    def test_sort_price_low_to_high(self, home_page: HomePage):
        results = home_page.search("hdmi cable")
        results.sort_by("price-asc-rank")
        prices = results.get_result_prices(limit=8)
        assert len(prices) >= 3, f"Not enough prices to validate sort: {prices}"
        assert prices == sorted(prices), f"Prices not ascending: {prices}"

    @allure.title("Sort by price high->low yields non-increasing prices")
    def test_sort_price_high_to_low(self, home_page: HomePage):
        results = home_page.search("hdmi cable")
        results.sort_by("price-desc-rank")
        prices = results.get_result_prices(limit=8)
        assert len(prices) >= 3, f"Not enough prices to validate sort: {prices}"
        assert prices == sorted(prices, reverse=True), f"Prices not descending: {prices}"

    @allure.title("Price-range filter constrains result prices")
    def test_price_range_filter(self, home_page: HomePage):
        results = home_page.search("backpack")
        applied = results.filter_by_price_range("20", "50")
        if not applied:
            pytest.skip("Price range inputs not present in this results layout")
        prices = results.get_result_prices(limit=8)
        assert prices, "No prices after applying price filter"
        in_range = [p for p in prices if 15 <= p <= 60]  # tolerance for coupons/variants
        assert len(in_range) >= len(prices) // 2, f"Prices ignore the filter: {prices}"

    @allure.title("4-stars-and-up rating filter changes the result set URL")
    def test_rating_filter(self, home_page: HomePage):
        results = home_page.search("headphones")
        applied = results.filter_by_rating_4_up()
        if not applied:
            pytest.skip("Rating refinement not present in this results layout")
        assert "p_72" in results.current_url, "Rating refinement not reflected in URL"

    @allure.title("Pagination moves to page 2 with a fresh result set")
    def test_pagination_next_page(self, home_page: HomePage):
        results = home_page.search("notebook")
        first_titles = results.get_result_titles(limit=5)
        moved = results.go_to_next_page()
        if not moved:
            pytest.skip("Pagination control not present")
        assert "page=2" in results.current_url
        assert results.get_result_titles(limit=5) != first_titles
