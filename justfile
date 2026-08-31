default:
    @just --list

dev-env:
    uv sync --group dev

# Открывает окно; можно сразу передать файл: `just run samples/gradient.png`.
run *ARGS:
    uv run infosec-hash {{ARGS}}

test:
    uv run pytest

lint:
    uv run ruff format
    uv run ruff check --fix
    uv run mypy

check:
    uv run ruff format --check
    uv run ruff check
    uv run mypy
    uv run pytest
