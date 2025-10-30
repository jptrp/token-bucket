.PHONY: test lint format typecheck all

all: lint typecheck test

test:
	pytest -q

lint:
	flake8 src tests

format:
	black src tests

typecheck:
	mypy src
