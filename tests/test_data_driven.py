"""
Data-driven testing from ALL THREE external sources:

  * CSV   -> negative login cases  (see tests/test_login.py)
  * JSON  -> search terms + expected keyword relevance
  * Excel -> product price-range expectations

`pytest.mark.parametrize` + utils.data_reader = the Python equivalent
of TestNG's @DataProvider.
"""
import allure
import pytest

from pages.home_page import HomePage
from utils.data_reader import read_excel, read_json

SEARCH_CASES = read_json("search_terms.json", key="searches")
PRODUCT_CASES = read_excel("products.xlsx")


@allure.feature("Data-Driven")
@pytest.mark.data_driven
class TestDataDriven:

    @allure.title("JSON-driven search: {case[term]!r}")
    @pytest.mark.parametrize("case", SEARCH_CASES,
                             ids=[c["id"] for c in SEARCH_CASES])
    def test_json_driven_search(self, home_page: HomePage, case):
        results = home_page.search(case["term"])
        assert results.result_count() >= case["min_results"], \
            f"Fewer than {case['min_results']} results for {case['term']!r}"
        titles = " ".join(results.get_result_titles(limit=8)).lower()
        assert any(kw.lower() in titles for kw in case["expected_keywords"]), \
            f"None of {case['expected_keywords']} found in top titles"

    @allure.title("Excel-driven price sanity: {case[search_term]!r}")
    @pytest.mark.parametrize("case", PRODUCT_CASES,
                             ids=[str(c["case_id"]) for c in PRODUCT_CASES])
    def test_excel_driven_price_ranges(self, home_page: HomePage, case):
        results = home_page.search(str(case["search_term"]))
        prices = results.get_result_prices(limit=8)
        assert prices, f"No prices for {case['search_term']!r}"
        low, high = float(case["min_price"]), float(case["max_price"])
        in_range = [p for p in prices if low <= p <= high]
        assert len(in_range) >= 1, \
            f"No result priced within ${low}-${high}; got {prices}"
