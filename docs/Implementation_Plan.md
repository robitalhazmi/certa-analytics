# Implementation Plan — Certa Analytics

## 1. Executive Summary & Strategic Positioning
**Certa Analytics** is a lean, open-source-powered SaaS platform designed to satisfy three aligned goals:
1. **Personal Utility:** 24/7 monitoring of your own websites, APIs, side projects, and chatbots with instant Telegram/Email alerts.
2. **Public Monetization (Indonesia-First):** A freemium B2B/prosumer SaaS tailored for Indonesian UMKM and digital agencies, priced in IDR with zero-friction QRIS & Virtual Account billing via **Mayar.id**.
3. **Portfolio & Data Analyst Alignment (Astra Daihatsu DSO Inspiration):** Demonstrates end-to-end digital channel operations—uptime/error monitoring, automated Excel catalog/pricing/outlet validation, lead-response SLA analytics, executive Excel reporting, and Tableau-ready data-mart exports, showcased via a **1-click 125-outlet Indonesian Automotive Demo Mode**.

---

## 2. System Architecture & Tech Stack

### 2.1 Hybrid Cloud Free-Tier + Coolify VPS Topology
To protect your shared **2 vCPU / 4 GB RAM** VPS (already running Coolify and other apps), workloads are split cleanly with **zero credit card requirements**:

```text
[Public Users / Agencies / Recruiters]
        │
        ▼ (HTTPS / Edge CDN)
┌───────────────────────────────────────────┐
│  Frontend: Next.js (App Router + ECharts) │  ← Vercel or Cloudflare Pages (Free)
└────────────────────┬──────────────────────┘
                     │ REST API + HTTP-only JWT Cookies
                     ▼ (HTTPS via Coolify Traefik + sslip.io)
┌───────────────────────────────────────────┐
│  Backend: FastAPI + Polars + DuckDB +     │  ← Coolify VPS (1 Docker container)
│  Pandera + OpenPyXL + APScheduler         │    Capped at 512 MB RAM (target 250–350 MB)
│  + Persistent Docker Volume (/data/files) │
└──────────┬─────────────────────┬──────────┘
           │                     │
           ▼                     ▼
┌────────────────────┐  ┌─────────────────────────────────┐
│ Neon PostgreSQL    │  │ External Integrations           │
│ (Free Tier, No CC) │  │ • Telegram Bot API (Alerts)     │
│ Transactional DB + │  │ • Resend / SMTP (Email Alerts)  │
│ APScheduler Store  │  │ • Outgoing Webhooks (WA/Slack)  │
└────────────────────┘  │ • Mayar.id (IDR QRIS/VA Billing)│
                        └─────────────────────────────────┘
```

### 2.2 Open-Source Market-Leader Stack
| Layer | Technology | Rationale |
| :--- | :--- | :--- |
| **Frontend** | Next.js (App Router), TypeScript, Tailwind CSS, Shadcn/UI, `next-intl` | Industry-standard React framework; SSR for public status pages & SEO; Bahasa Indonesia default + English toggle. |
| **Data Visualization** | Apache ECharts | Handles Tableau-grade interactive charts (funnels, heatmaps, SLA distributions, time-series) in-browser with zero BI server RAM cost. |
| **Backend API** | Python 3.12, FastAPI, Pydantic v2, SQLAlchemy 2.0 (Async), Alembic | High-performance async Python API; native ecosystem for data analysis. |
| **Data & Validation Engine** | Polars, Pandera, DuckDB, OpenPyXL / XlsxWriter | Ultra-fast, low-memory CSV/Excel parsing, schema/anomaly validation, embedded OLAP SQL analytics, and formatted Excel report generation. |
| **Scheduler** | APScheduler (PostgreSQL job store) | Runs uptime checks and scheduled catalog audits without needing Redis/Valkey. |
| **Database** | Neon PostgreSQL (Free Tier) | Managed serverless Postgres; keeps database RAM off the shared VPS. |
| **File Storage** | Local Coolify Docker Volume via `StorageAdapter` | Zero credit card; clean interface allows drop-in swap to S3/R2 later. |
| **Auth** | FastAPI-owned Auth (Argon2id, Google OAuth2, HTTP-only JWT, API Keys) | Single source of truth for web sessions, webhook ingestion, and background workers. |

---

## 3. Core Product Modules (Phased Build)

### Phase 1: Channel Monitoring, Status Pages, Auth & Monetization (First Live Release)
- **Multi-Tenant Auth & Workspaces:** Email/Password + Google OAuth2. Every user automatically receives a `Personal` workspace; Agency tier unlocks multiple client workspaces and team roles (`owner`, `admin`, `member`).
- **Digital Channel Monitors:**
  - HTTP/HTTPS Uptime & Response Latency (1-min or 5-min intervals).
  - SSL Certificate expiry tracking.
  - JSON API payload health assertions (status code + key/value check).
  - Chatbot webhook heartbeat & latency checks.
- **Public & Client Status Pages:** Clean `/status/[slug]` SSR pages showing 30-day uptime bars and incident history (white-labelable on Agency tier).
- **Alerting Engine:** Telegram Bot (instant chat notifications), Email (Resend/SMTP), and Outgoing Webhooks (compatible with WhatsApp gateways like Fonnte/Wablas/WAHA, Discord, Slack).
- **IDR Monetization (Mayar.id):**
  - **Free (`Rp 0`):** 3 monitors (5-min interval), 1 workspace, 2 catalog validations/mo, Telegram/Email alerts.
  - **UMKM Pro (`Rp 129.000/bln`):** 25 monitors (1-min interval), scheduled live website vs. Excel price checks, Lead SLA dashboard, automated Excel reports, custom webhooks.
  - **Agency (`Rp 399.000/bln`):** 100+ monitors, multi-client workspaces, white-label status pages, team roles.
  - Webhook listener (`/api/v1/billing/mayar/webhook`) verifies signature and upgrades workspace plan automatically.

### Phase 2: Automated Catalog, Pricing & Outlet Data Validator
- **Excel/CSV Ingestion:** Drag-and-drop upload of product, pricing, or branch/outlet spreadsheets (`.xlsx`/`.csv`) with downloadable Indonesian/English starter templates.
- **Pandera + Polars Validation Engine:**
  - Checks required columns, data types, duplicate SKUs/outlet codes, missing coordinates/phone numbers, and statistical price outliers (e.g., Z-score / IQR anomalies or sudden >30% price drops).
- **Live Website Cross-Check (Pro/Agency):** Optionally crawls listed product/outlet URLs to flag HTTP 404s, broken links, or price mismatches between the spreadsheet and live page.
- **Validation Report:** Interactive error table + downloadable highlighted `.xlsx` correction sheet.

### Phase 3: Lead SLA Analytics, Executive Reports & Automotive Demo Mode
- **Lead & Chatbot Event Ingestion:**
  - **JSON Webhook API** (`/api/v1/ingest/leads` authenticated via Workspace API Key) for live integration with websites, chatbots, n8n, or WhatsApp gateways.
  - **Excel/CSV Bulk Upload** for teams tracking leads in spreadsheets.
- **DuckDB OLAP Analytics & Apache ECharts Dashboards:**
  - Lead-response time SLA compliance (e.g., % responded under 15 minutes, median/P95 response time).
  - Channel conversion funnels (Website vs. App vs. Chatbot).
  - Outlet/branch performance leaderboard and anomaly detection.
- **Automated Exports:**
  - **Executive Excel Report (`.xlsx`):** Multi-sheet formatted workbook (Executive Summary, SLA Breakdown, Outlet Performance, Raw Clean Data) via `XlsxWriter`/`OpenPyXL`.
  - **Tableau-Ready Data Mart Export:** Clean star-schema `.csv` / `.xlsx` bundle ready to connect directly to Tableau Public.
- **1-Click Interactive Demo Mode:** Accessible from the landing page without signup. Loads a read-only sandbox pre-populated with a realistic **125-outlet Indonesian automotive dealership network** (vehicle catalog pricing, outlet health, and 30 days of web/app/chatbot lead-response logs).

---

## 4. High-Level Database Schema (PostgreSQL)

- `users` (`id`, `email`, `password_hash`, `full_name`, `google_id`, `locale`, `created_at`)
- `workspaces` (`id`, `name`, `slug`, `plan_tier`, `mayar_customer_id`, `plan_expires_at`, `created_at`)
- `workspace_members` (`workspace_id`, `user_id`, `role`)
- `api_keys` (`id`, `workspace_id`, `name`, `key_hash`, `last_used_at`, `created_at`)
- `monitors` (`id`, `workspace_id`, `name`, `type`, `target_url`, `interval_sec`, `expected_status`, `json_assertion`, `is_public`, `is_active`, `created_at`)
- `check_results` (`id`, `monitor_id`, `status_code`, `latency_ms`, `ssl_days_left`, `is_up`, `error_message`, `checked_at`)
- `alert_channels` (`id`, `workspace_id`, `type`, `config_json`, `is_active`)
- `catalog_audits` (`id`, `workspace_id`, `filename`, `storage_key`, `total_rows`, `error_count`, `summary_json`, `created_at`)
- `lead_events` (`id`, `workspace_id`, `channel`, `outlet_code`, `lead_created_at`, `first_response_at`, `response_sec`, `status`, `metadata_json`)

---

## 5. GitHub Repository Best-Practice Checklist

1. **Visibility & License:** Public repository (`certa-analytics`) with `MIT` (or `Apache-2.0`) license and a portfolio-grade `README.md` (architecture diagram, live demo link, screenshots, quickstart).
2. **Branch Protection (`main`):**
   - Require Pull Request before merging (no direct pushes to `main`).
   - Require status checks to pass (`api-lint-test`, `web-lint-typecheck`).
   - Require linear history or squash merges.
3. **Commit Hygiene:** Enforce Conventional Commits (`feat:`, `fix:`, `docs:`, `refactor:`, `chore:`, `test:`).
4. **Security & Secrets:**
   - Enable **Dependabot** alerts & version updates for `pip`/`uv` and `pnpm`.
   - Enable GitHub **Secret Scanning** & push protection.
   - Maintain `.gitignore` and `.env.example` files in both `apps/api` and `apps/web`.
5. **CI/CD Pipelines (`.github/workflows/`):**
   - `ci.yml`: Runs on every PR to `develop`/`main` (`ruff`, `pytest`, `pnpm lint`, `tsc --noEmit`, `next build`).
   - `deploy-api.yml` (or Coolify GitHub App auto-deploy): Triggers Coolify webhook on merge to `main`.
6. **Templates:** Include `.github/PULL_REQUEST_TEMPLATE.md` and `.github/ISSUE_TEMPLATE/` (Bug Report, Feature Request).