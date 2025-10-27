.PHONY: install format lint test run

install:
	pip install -r requirements.txt

format:
	black core ui pages tests

lint:
	ruff check core ui pages tests

mypy:
	mypy core ui pages

test:
	pytest

run:
	streamlit run app.py
