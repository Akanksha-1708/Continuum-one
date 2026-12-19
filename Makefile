PYTHON ?= python
VENV_DIR := .venv

ifeq ($(OS),Windows_NT)
VENV_PYTHON := $(VENV_DIR)/Scripts/python
else
VENV_PYTHON := $(VENV_DIR)/bin/python
endif

.PHONY: env lint test check run

env:
	$(PYTHON) -m venv $(VENV_DIR)
	$(VENV_PYTHON) -m pip install -r backend/requirements-dev.txt

lint:
	$(VENV_PYTHON) -m ruff check backend/app backend/tests

test:
	$(VENV_PYTHON) -m pytest backend/tests -q

check: lint test

run:
	$(VENV_PYTHON) -m uvicorn app.main:app --app-dir backend --reload
