.PHONY: install test smoke regression validation data-driven parallel chrome firefox edge report clean

install:
	pip install -r requirements.txt

test:
	pytest

smoke:
	pytest -m smoke

regression:
	pytest -m regression

validation:
	pytest -m validation

data-driven:
	pytest -m data_driven

parallel:
	pytest -n 4

chrome:
	pytest --browser chrome

firefox:
	pytest --browser firefox

edge:
	pytest --browser edge

report:
	allure serve reports/allure-results

clean:
	rm -rf reports .pytest_cache __pycache__
