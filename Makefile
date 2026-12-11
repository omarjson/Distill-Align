.PHONY: help install install-all install-dev lock test test-unit test-integration test-bench bench test-property screenshots lint format type-check clean build docs docs-serve pre-commit check

help: ## Show this help message
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | sort | awk 'BEGIN {FS = ":.*?## "}; {printf "\033[36m%-20s\033[0m %s\n", $$1, $$2}'

install: ## Install runtime dependencies
	poetry install --only main

install-dev: ## Install with the dev group
	poetry install --with dev

install-all: ## Install every dependency group and extra
	poetry install --all-groups --all-extras

lock: ## Regenerate poetry.lock from pyproject.toml
	poetry lock

test: ## Run the test suite (unit, integration, property)
	poetry run pytest

test-unit: ## Run unit tests only
	poetry run pytest tests/unit

test-integration: ## Run integration tests only
	poetry run pytest tests/integration

test-property: ## Run property-based tests (Hypothesis)
	poetry run pytest tests/property

test-bench: ## Run benchmarks (no coverage gate)
	poetry run pytest tests/benchmarks --benchmark-only --no-cov

bench: test-bench ## Alias for test-bench

screenshots: ## Regenerate docs/assets/screenshots from real TUI/CLI runs
	poetry run pytest tests/screenshots -m screenshots --no-cov -o addopts="-q"

lint: ## Run linter
	poetry run ruff check src/ tests/

format: ## Format code
	poetry run ruff format src/ tests/

type-check: ## Run type checking
	poetry run mypy src/

clean: ## Clean build artifacts
	poetry run python -c "
import shutil, pathlib
dirs = ['build', 'dist', '.pytest_cache', '.mypy_cache', '.ruff_cache', 'htmlcov', 'site']
files = ['.coverage', 'coverage.xml']
for d in dirs:
    p = pathlib.Path(d)
    if p.exists():
        shutil.rmtree(p)
        print(f'Removed {d}')
for f in files:
    p = pathlib.Path(f)
    if p.exists():
        p.unlink()
        print(f'Removed {f}')
for d in pathlib.Path('.').rglob('__pycache__'):
    shutil.rmtree(d)
    print(f'Removed {d}')
for p in pathlib.Path('.').rglob('*.egg-info'):
    shutil.rmtree(p)
    print(f'Removed {p}')
for p in pathlib.Path('.').rglob('*.egg'):
    p.unlink()
    print(f'Removed {p}')
"

build: ## Build the wheel and sdist (attach them to a GitHub Release)
	poetry build

docs: ## Build documentation
	poetry run mkdocs build

docs-serve: ## Serve documentation locally
	poetry run mkdocs serve

pre-commit: ## Run pre-commit hooks
	poetry run pre-commit run --all-files

check: lint type-check test ## Run all checks

.DEFAULT_GOAL := help
