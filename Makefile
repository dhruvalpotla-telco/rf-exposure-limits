PYTHON ?= python3

.PHONY: test figures all

test:
	PYTHONPATH=src $(PYTHON) -m pytest -q

figures:
	PYTHONPATH=src $(PYTHON) scripts/make_figures.py

all: test figures
