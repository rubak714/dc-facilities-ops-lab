# Shortcuts for the commands I run most. `make help` lists them.

.PHONY: help install test lint format demo clean

help:
	@echo "make install  install the lab with dev tools"
	@echo "make test     run the tests"
	@echo "make lint     lint and check formatting"
	@echo "make format   format the code"
	@echo "make demo     run a whole shift and write reports to out/"
	@echo "make clean    remove generated files"

install:
	pip install -e ".[dev]"

test:
	pytest

lint:
	ruff check src tests
	ruff format --check src tests

format:
	ruff format src tests

demo:
	dcops brief
	dcops incident -o out/incidents
	dcops rca -o out/rca
	dcops summary -o out/trend_summary.md
	dcops dashboard -o out/site.html

clean:
	rm -rf out .pytest_cache .ruff_cache build dist src/*.egg-info .coverage
