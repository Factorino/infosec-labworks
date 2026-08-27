default:
    @just --list

dev-env:
    uv sync --group dev

# Copies the tracked templates, skipping whatever already exists.
init-configs:
    #!/usr/bin/env bash
    set -euo pipefail
    for pair in ".config/configs.toml.example:.config/configs.toml" ".config/.env.example:.config/.env"; do
        src="${pair%%:*}"; dst="${pair##*:}"
        if [ -e "$dst" ]; then echo "skip $dst"; else cp "$src" "$dst"; echo "created $dst"; fi
    done

lint:
    uv run ruff format
    uv run ruff check --fix
    uv run mypy

check:
    uv run ruff format --check
    uv run ruff check
    uv run mypy

# The CLI is the front door: `just cli api start`, `just cli db status`, ...
cli *ARGS:
    uv run infosec {{ARGS}}

# Create the store on a fresh checkout: asks for a passphrase, seeds ADMIN.
init-store:
    uv run infosec passphrase set

start:
    uv run infosec api start

stop:
    uv run infosec api stop

status:
    uv run infosec info doctor

logs:
    uv run infosec api logs

# Unlocks, migrates, locks again.
migrate:
    uv run infosec db migrate

# Needs the store unlocked, so go through `just cli db unlock` first.
generate-migration NAME:
    uv run alembic revision --autogenerate -m "{{NAME}}"

# Docker

# Passes --env-file only when it exists, so a fresh clone still comes up.
[private]
dc *ARGS:
    #!/usr/bin/env bash
    set -euo pipefail
    files=(-f docker/docker-compose.yml)
    [ "${WEB:-0}" = "1" ] && files+=(-f docker/docker-compose.web.yml)
    env_flag=()
    [ -f .config/.env ] && env_flag=(--env-file .config/.env)
    docker compose "${files[@]}" "${env_flag[@]}" {{ARGS}}

up:
    @just dc up --build

up-silent:
    @just dc up --build -d

# Same, plus the frontend from ../infosec-labworks-frontend.
up-web:
    @WEB=1 just dc up --build

docker-logs:
    @just dc logs -f

down:
    @just dc down

# Drops the volume too — the encrypted store goes with it.
clear:
    @just dc down -v
