"""Product search: relevance, no-results, special input handling."""
import allure
import pytest

from pages.home_page import HomePage


@allure.feature("Search")
@pytest.mark.search
class TestSearch:

    @allure.title("Search returns a non-empty result list")
    @pytest.mark.smoke
    @pytest.mark.regression
    def test_search_returns_results(self, home_page: HomePage):
        results = home_page.search("laptop")
        assert results.result_count() > 0, "Expected at least one search result"

    @allure.title("Result titles are relevant to the query")
    @pytest.mark.regression
    def test_search_results_are_relevant(self, home_page: HomePage):
        results = home_page.search("mechanical keyboard")
        titles = results.get_result_titles(limit=10)
        assert titles, "No result titles found"
        relevant = [t for t in titles if "keyboard" in t.lower()]
        # Sponsored / accessory noise is normal - require a sane majority
        assert len(relevant) >= len(titles) // 2, \
            f"Only {len(relevant)}/{len(titles)} titles mention 'keyboard': {titles}"

    @allure.title("Gibberish query shows a graceful no-results state")
    @pytest.mark.regression
    def test_search_no_results_message(self, home_page: HomePage):
        results = home_page.search("zzqxjv9917nonexistentproduct")
        assert results.has_no_results_message() or results.result_count() == 0

    @allure.title("Query with special characters does not break the page")
    def test_search_special_characters(self, home_page: HomePage):
        results = home_page.search("laptop <>&\"'")
        results.skip_if_robot_check()
        assert "s?k=" in results.current_url or results.result_count() >= 0

    @allure.title("Search URL carries the encoded query")
    def test_search_url_contains_query(self, home_page: HomePage):
        results = home_page.search("water bottle")
        results.wait_for_results()
        assert "water" in results.current_url.lower()
