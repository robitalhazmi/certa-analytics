UV ?= uv
PNPM ?= pnpm
DOCKER_COMPOSE ?= docker compose

.PHONY: help install install-api install-web dev-api dev-web lint lint-api lint-web format typecheck test build check docker-build docker-up docker-down health

help:
	@echo "Certa Analytics — Local Development Commands"
	@echo ""
	@echo "  make install       Install backend (uv) and frontend (pnpm) dependencies"
	@echo "  make dev-api       Start FastAPI dev server on http://localhost:8000"
	@echo "  make dev-web       Start Next.js dev server on http://localhost:3000"
	@echo "  make lint          Run Ruff (api) and ESLint (web)"
	@echo "  make format        Format backend code with Ruff"
	@echo "  make typecheck     Run Mypy (api) and TypeScript tsc (web)"
	@echo "  make test          Run backend pytest suite"
	@echo "  make build         Run Next.js production build"
	@echo "  make check         Run all linters, typechecks, and tests"
	@echo "  make docker-build  Build the production FastAPI Docker image"
	@echo "  make docker-up     Start local PostgreSQL + API containers via Docker Compose"
	@echo "  make docker-down   Stop local Docker Compose stack"
	@echo "  make health        Query local API /api/v1/health endpoint"

install: install-api install-web

install-api:
	cd apps/api && $(UV) sync --all-groups

install-web:
	cd apps/web && $(PNPM) install

dev-api:
	cd apps/api && $(UV) run uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

dev-web:
	cd apps/web && $(PNPM) dev

lint: lint-api lint-web

lint-api:
	cd apps/api && $(UV) run ruff check . && $(UV) run ruff format --check .

lint-web:
	cd apps/web && $(PNPM) lint

format:
	cd apps/api && $(UV) run ruff format .

typecheck:
	cd apps/api && $(UV) run mypy app tests
	cd apps/web && $(PNPM) typecheck

test:
	cd apps/api && $(UV) run pytest -v

build:
	cd apps/web && $(PNPM) build

check: lint typecheck test

docker-build:
	docker build -t certa-analytics-api:local ./apps/api

docker-up:
	$(DOCKER_COMPOSE) up -d --build

docker-down:
	$(DOCKER_COMPOSE) down

health:
	curl -fsS http://127.0.0.1:8000/api/v1/health && echo ""
