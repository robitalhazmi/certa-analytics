# AGENTS.md — Certa Analytics Engineering & AI Agent Guardrails

This file defines the non-negotiable architecture, coding standards, and workflow rules for **Certa Analytics** (`certa-analytics`). Any AI coding agent (including Antigravity IDE) or contributor working in this repository MUST follow these rules.

## 1. Project Identity & Core Mission
- **Product Name:** Certa Analytics (derived from Latin *certus* — verified, reliable, accurate).
- **Mission:** A lean, multi-tenant SaaS platform combining **Digital Channel Monitoring** (websites, APIs, chatbots), **Automated Catalog/Pricing Excel Validation**, and **Lead-Response SLA Analytics**—built for Indonesian UMKM, digital agencies, and personal site monitoring, with an automotive dealership Demo Mode inspired by enterprise DSO operations.
- **Language Policy:** UI is bilingual with **Bahasa Indonesia (`id`) as default** and **English (`en`) toggle**. Never hardcode user-facing copy in components; always use i18n message keys (`messages/id.json` and `messages/en.json`).
- **Theme Policy:** **Light-first** executive aesthetic with a **Dark Mode** toggle (Tailwind CSS + Shadcn/UI CSS variables).

## 2. Monorepo Structure (Strict)
```text
certa-analytics/
├── apps/
│   ├── web/                  # Next.js (App Router, TypeScript, Tailwind, Shadcn/UI, Apache ECharts)
│   └── api/                  # Python 3.12 + FastAPI + Polars + Pandera + DuckDB + APScheduler
├── packages/
│   └── demo-data/            # Synthetic 125-outlet Indonesian automotive dealership dataset & generators
├── docs/
│   ├── Implementation_Plan.md
│   ├── Task.md
│   └── Walkthrough.md
├── .github/
│   ├── workflows/            # CI/CD pipelines (lint, test, build)
│   ├── ISSUE_TEMPLATE/
│   └── PULL_REQUEST_TEMPLATE.md
├── AGENTS.md
└── README.md
```

## 3. Hard Resource & Infrastructure Constraints
- **Shared VPS Limit:** The backend runs on a shared **2 vCPU / 4 GB RAM** VPS with Coolify and other existing apps.
  - **NEVER** add heavy services (Redis, RabbitMQ, Metabase, Superset, Elasticsearch, or Celery) in v1.
  - Keep the FastAPI container memory limit strictly capped at **`512m`** (target idle/normal usage: **250–350 MB RAM**).
  - Use **APScheduler** backed by **Neon PostgreSQL** for scheduled monitoring and validation jobs.
  - Use **Polars** and **DuckDB** (in-process/file-backed) for data transformations and OLAP aggregations—never load unbounded DataFrames into RAM.
- **Zero Credit Card Policy:** All third-party services (Neon Postgres, Vercel/Cloudflare Pages, Mayar.id, Telegram Bot API, Resend/SMTP) and local Docker volume file storage must work without requiring a credit card.
- **Storage Abstraction:** Never write raw `open()` calls to local disk inside business logic. Always route file uploads (`.xlsx`/`.csv`) and generated reports through `apps/api/app/services/storage.py` (`StorageAdapter` interface) so it can swap to S3/R2 later.

## 4. Backend Rules (`apps/api`)
- **Python Version:** 3.12+, managed with **`uv`** (fast, deterministic lockfile).
- **Framework:** FastAPI with full async/await (`httpx.AsyncClient`, `sqlalchemy.ext.asyncio` + `asyncpg`).
- **Auth Ownership:** FastAPI is the single source of truth for authentication (Email/Password with Argon2id, Google OAuth2, HTTP-only JWT cookies, and Workspace API keys).
- **Multi-Tenancy:** Every domain table (`monitors`, `check_results`, `catalog_uploads`, `lead_events`, `alert_channels`) MUST include `workspace_id` and enforce workspace-scoped queries at the service/repository layer.
- **Linting & Formatting:** `ruff check` and `ruff format` must pass with zero warnings.
- **Testing:** `pytest` + `pytest-asyncio` with isolated test DB fixtures. Every new endpoint or validation rule requires unit/integration tests.

## 5. Frontend Rules (`apps/web`)
- **Framework:** Next.js (App Router) + TypeScript (`strict: true`) + Tailwind CSS + Shadcn/UI.
- **Charts:** Use **Apache ECharts** (`echarts`) wrapped in responsive client components. Do not introduce secondary charting libraries.
- **State & Fetching:** Use TanStack Query for server state and typed API clients pointing to `NEXT_PUBLIC_API_URL`.
- **Linting & Typecheck:** `pnpm lint` and `pnpm typecheck` (`tsc --noEmit`) must pass before any commit.

## 6. Git & GitHub Workflow Rules
- **Branching:** `main` (production) ← `develop` (integration) ← `feat/*`, `fix/*`, `chore/*`, `docs/*`.
- **Commits:** Strict **Conventional Commits** (`feat(api): ...`, `fix(web): ...`, `docs: ...`, `chore(ci): ...`).
- **Security:** Never commit `.env` files, real API keys, JWT secrets, or Mayar webhook tokens. Always update `.env.example` when adding new environment variables.
- **Task Discipline:** Before implementing a feature, check `docs/Task.md`, implement one cohesive vertical slice, run linters/tests, and check off completed items.