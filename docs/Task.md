# Task Checklist — Certa Analytics

Track progress sequentially in Antigravity IDE. Keep PRs small, tested, and aligned with `AGENTS.md`.

---

## Phase 0: Repository, Local Linux Setup & Cloud Foundation
- [x] **0.1 GitHub Repo Setup:**
  - [x] Add `MIT` license, `.gitignore`, `.editorconfig`, `README.md`, `AGENTS.md`, `docs/`, PR/Issue templates, Dependabot config, and local branches (`main` → `develop` → `feat/phase0-foundation`).
  - [x] Create public GitHub repo `certa-analytics`, push branches (`main`, `develop`, `feat/phase0-foundation`), and configure branch protection + security scanning (Dependabot alerts/updates, Secret Scanning, push protection) on `main` + `develop`.
- [x] **0.2 Monorepo Scaffold:** Initialize `apps/web` (Next.js App Router + TypeScript + Tailwind + Shadcn/UI + `next-intl` + Light/Dark & `id`/`en` toggles + TanStack Query), `apps/api` (Python 3.12 + `uv` + FastAPI + Async SQLAlchemy/Alembic + Pydantic Settings + Structlog + `LocalStorageAdapter` + Ruff + Mypy + Pytest + multi-stage `Dockerfile`), `packages/demo-data` placeholder, `docker-compose.yml`, and `Makefile`.
- [ ] **0.3 Cloud Services Provisioning (Zero CC):**
  - [ ] *(Manual)* Create **Neon PostgreSQL** project (`dev` and `prod` branches) and copy `DATABASE_URL`.
  - [ ] *(Manual)* Create **Coolify** service for `apps/api` with `Dockerfile`, `512m` memory limit, persistent volume `/data/files`, and `sslip.io` HTTPS domain.
  - [ ] *(Manual)* Connect `apps/web` to **Vercel** (or Cloudflare Pages) with `NEXT_PUBLIC_API_URL`.
- [x] **0.4 CI Pipeline:** Add `.github/workflows/ci.yml` running `ruff`, `mypy`, `pytest`, `pnpm lint`, `pnpm typecheck`, `pnpm build`, and FastAPI Docker build + 512 MB smoke test on every PR.
- [ ] **0.5 Health Check Verification:**
  - [x] Implement and verify `GET /api/v1/health` (+ `/health` alias) locally with Docker Compose PostgreSQL (`58.28 MiB / 512 MiB` RAM) and live `apps/web` connectivity shell.
  - [ ] *(Manual)* Deploy `/api/v1/health` & `/health` on Coolify (`sslip.io`) and verify end-to-end connection from hosted `apps/web`.

---

## Phase 1: Channel Monitoring, Status Pages, Auth & IDR Billing (MVP Launch)
- [ ] **1.1 Database & Migrations:** Configure SQLAlchemy 2.0 async engine + Alembic; create initial migrations for `users`, `workspaces`, `workspace_members`, `api_keys`, `monitors`, `check_results`, and `alert_channels`.
- [ ] **1.2 FastAPI Auth & Multi-Tenancy:**
  - [ ] Implement Email/Password registration & login (Argon2id + HTTP-only JWT cookies).
  - [ ] Implement Google OAuth2 login flow.
  - [ ] Auto-create default Personal Workspace on signup and add workspace-scoping dependency.
- [ ] **1.3 Monitoring Engine (APScheduler + httpx):**
  - [ ] Implement async HTTP uptime, latency, SSL expiry, and JSON payload checker.
  - [ ] Wire APScheduler with Neon Postgres job store; enforce plan-based check intervals (5-min Free / 1-min Pro).
- [ ] **1.4 Alerting Engine:**
  - [ ] Build Telegram Bot alert sender + workspace chat ID linking.
  - [ ] Build Email alert sender (Resend/SMTP) and Outgoing Webhook dispatcher (WhatsApp gateway / Discord / Slack).
- [ ] **1.5 Frontend App Shell & i18n:**
  - [ ] Set up `next-intl` with Bahasa Indonesia (`id`) default and English (`en`) toggle.
  - [ ] Build Light-first / Dark-toggle dashboard layout, Monitor CRUD UI, and Apache ECharts latency/uptime charts.
  - [ ] Build public SSR Status Page (`/status/[slug]`).
- [ ] **1.6 Monetization (Mayar.id):**
  - [ ] Build Pricing page (Free / UMKM Pro / Agency in IDR) and Mayar checkout redirect.
  - [ ] Implement `/api/v1/billing/mayar/webhook` to verify payment and upgrade `workspaces.plan_tier`.
  - [ ] Enforce plan quotas (monitor count, check interval, workspace count).

---

## Phase 2: Automated Catalog, Pricing & Outlet Data Validator
- [ ] **2.1 Storage Adapter:** Implement `StorageAdapter` in `apps/api/app/services/storage.py` backed by Coolify persistent volume (`/data/files`).
- [ ] **2.2 Validation Engine (Polars + Pandera):**
  - [ ] Create starter `.xlsx`/`.csv` templates (Products/Pricing & Outlets/Branches).
  - [ ] Implement schema validation (missing required fields, invalid formats, duplicate IDs).
  - [ ] Implement statistical price anomaly detection (IQR / Z-score outliers).
- [ ] **2.3 Live Website Cross-Check:** Add async URL checker for catalog/outlet links (detect 404s and optional price-mismatch flags).
- [ ] **2.4 Validator UI & Error Export:**
  - [ ] Build drag-and-drop upload UI + interactive error summary table.
  - [ ] Generate downloadable highlighted `.xlsx` error report via OpenPyXL.

---

## Phase 3: Lead SLA Analytics, Executive Reports & Automotive Demo Mode
- [ ] **3.1 Lead Ingestion:**
  - [ ] Build Workspace API Key management UI & backend hashing.
  - [ ] Implement `POST /api/v1/ingest/leads` JSON webhook endpoint (website/app/chatbot/WhatsApp).
  - [ ] Implement bulk Excel/CSV lead log uploader.
- [ ] **3.2 DuckDB OLAP & ECharts Dashboards:**
  - [ ] Build DuckDB analytical queries for SLA compliance (<15 min response), median/P95 response time, channel funnels, and outlet leaderboards.
  - [ ] Build interactive Apache ECharts dashboard with date-range and channel filters.
- [ ] **3.3 Executive Excel & Tableau Exports:**
  - [ ] Build multi-sheet formatted Executive Excel Report generator (`XlsxWriter`/`OpenPyXL`).
  - [ ] Build 1-click Tableau-ready star-schema `.csv`/`.xlsx` data-mart export.
- [ ] **3.4 1-Click Automotive Demo Mode:**
  - [ ] Create `packages/demo-data` generator script (125 Indonesian automotive outlets, vehicle pricing catalog with intentional anomalies, 30 days of web/app/chatbot lead logs).
  - [ ] Add "Coba Demo Interaktif / Try Live Demo" button on landing page launching a read-only pre-seeded sandbox.
- [ ] **3.5 Portfolio Polish:** Capture screenshots/GIFs, publish a companion Tableau Public workbook using the exported data mart, and finalize `README.md`.