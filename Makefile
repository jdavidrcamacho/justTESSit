.DEFAULT_GOAL := help

.PHONY: help install check-format fix-format check-lint check-type \
	check-docstring check-static fix-static run-tests run-examples run-online-example \
	build-package check-package check-all clean

PYTHON_FILES := justtessit tests examples

help:
	@echo "Available targets: install, check-static, fix-static, run-tests,"
	@echo "run-examples, run-online-example, check-package, check-all, clean"

install:
	poetry install

check-format:
	poetry run ruff format --check $(PYTHON_FILES)

fix-format:
	poetry run ruff format $(PYTHON_FILES)

check-lint:
	poetry run ruff check $(PYTHON_FILES)

check-type:
	poetry run mypy justtessit tests

check-docstring:
	poetry run pydocstyle --select=D100,D104 justtessit

check-static: check-format check-lint check-type check-docstring

fix-static:
	poetry run ruff check --fix $(PYTHON_FILES)
	$(MAKE) fix-format

run-tests:
	poetry run pytest --cov=justtessit --cov-report=term-missing

run-examples:
	poetry run python examples/check_coordinates.py

run-online-example:
	poetry run python examples/check_stars.py

build-package:
	poetry build

check-package: build-package
	poetry run twine check dist/*

check-all: check-static run-tests check-package

clean:
	rm -rf build dist .coverage .mypy_cache .pytest_cache .ruff_cache
