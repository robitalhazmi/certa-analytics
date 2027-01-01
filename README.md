# Certa Analytics

> **Verified, reliable digital channel monitoring, automated catalog validation, and lead-response SLA analytics** — built for Indonesian UMKM, digital agencies, and enterprise-inspired operations.

[![CI](https://github.com/robitalhazmi/certa-analytics/actions/workflows/ci.yml/badge.svg)](https://github.com/robitalhazmi/certa-analytics/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)

## Architecture Overview

Certa Analytics runs on a lean, zero-credit-card hybrid topology engineered to protect a shared **2 vCPU / 4 GB RAM** VPS while staying production-grade:

```text
Next.js Frontend (Vercel / Cloudflare Pages — Free)
  │  App Router, TypeScript, Tailwind CSS, Shadcn/UI, next-intl (id/en), TanStack Query
  ▼  REST API (HTTPS via Coolify Traefik + sslip.io)
FastAPI Backend (Coolify VPS — 1 container, ≤ 512 MB RAM cap)
  │  Python 3.12, uv, SQLAlchemy 2.0 Async, Alembic, StorageAdapter (/data/files)
  ├──► Neon PostgreSQL (Free Tier — transactional DB + APScheduler job store)
  └──► External Integrations (Telegram Bot, Resend/SMTP, Webhooks, Mayar.id IDR Billing)
```

## Monorepo Structure

```text
certa-analytics/
├── apps/
│   ├── web/                  # Next.js frontend (Bahasa Indonesia default + English toggle, Light-first + Dark toggle)
│   └── api/                  # FastAPI backend (Python 3.12, uv, async SQLAlchemy, Alembic, StorageAdapter)
├── packages/
│   └── demo-data/            # Synthetic 125-outlet automotive dataset (Phase 3)
├── docs/
│   ├── Implementation_Plan.md
│   ├── Task.md
│   └── Walkthrough.md
├── .github/                  # CI workflows, Dependabot, PR & Issue templates
├── docker-compose.yml        # Local PostgreSQL + 512 MB capped FastAPI stack
├── Makefile                  # Unified local dev, lint, test, and build targets
└── AGENTS.md                 # Engineering & AI agent guardrails
```

## Local Linux Quickstart

### Prerequisites
- **Python 3.12+** and **[`uv`](https://docs.astral.sh/uv/)**
- **Node.js 22+** (or 20+) and **[`pnpm`](https://pnpm.io/)**
- **Docker & Docker Compose** (optional, for offline local PostgreSQL and container testing)

### 1. Configure Environment Variables
```bash
cp apps/api/.env.example apps/api/.env
cp apps/web/.env.example apps/web/.env.local
```

### 2. Install Dependencies
```bash
make install
```

### 3. Run Locally

**Option A — Native dev servers (hot reload):**
```bash
# Optional: start local PostgreSQL container
docker compose up -d postgres

# Terminal 1: FastAPI backend (http://localhost:8000)
make dev-api

# Terminal 2: Next.js frontend (http://localhost:3000)
make dev-web
```

**Option B — Full local Docker backend (PostgreSQL + 512 MB capped API):**
```bash
make docker-up
make health
```

### 4. Verify Code Quality & Tests
```bash
make check    # Runs ruff, mypy, pytest, pnpm lint, pnpm typecheck
make build    # Runs Next.js production build
```

## Key Endpoints (Phase 0)

| Endpoint | Description |
| :--- | :--- |
| `GET /api/v1/health` | Canonical health check: app status, version, environment, async DB connectivity & latency, RSS memory usage vs. 512 MB cap, and active storage backend. |
| `GET /health` | Lightweight alias returning the same health payload for Coolify/Traefik probes. |
| `GET /docs` | Interactive OpenAPI / Swagger UI (non-production environments). |

## Project Specifications

- [AGENTS.md](AGENTS.md) — Non-negotiable engineering & resource constraints
- [docs/Implementation_Plan.md](docs/Implementation_Plan.md) — Architecture, phases, database schema, GitHub checklist
- [docs/Task.md](docs/Task.md) — Phased execution checklist
- [docs/Walkthrough.md](docs/Walkthrough.md) — Local Linux & zero-credit-card deployment walkthrough

## License

Released under the [MIT License](LICENSE).
