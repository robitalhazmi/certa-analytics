# Developer Walkthrough — Certa Analytics (Linux + Antigravity IDE)

This step-by-step guide walks you through setting up **Certa Analytics** on your Linux laptop, configuring GitHub best practices, and deploying to **Neon PostgreSQL**, **Coolify (`sslip.io`)**, and **Vercel**.

---

## 1. Local Linux Prerequisites
Ensure the following tools are installed on your Linux machine:
- **Git** (`git --version`)
- **Python 3.12+** and **`uv`** (`curl -LsSf https://astral.sh/uv/install.sh | sh`)
- **Node.js 20+** and **`pnpm`** (`corepack enable && corepack prepare pnpm@latest --activate`)
- **Docker** (optional locally, used for testing the production FastAPI container before pushing to Coolify)
- **GitHub CLI** (`gh`) for fast repository and branch-protection setup.

---

## 2. GitHub Repository Setup (Best Practices)
1. **Create the Public Repository:**
   ```bash
   mkdir certa-analytics && cd certa-analytics
   git init -b main
   gh repo create certa-analytics --public --source=. --remote=origin
   ```
2. **Place Blueprint Files:**
   - Put `AGENTS.md` in the repository root.
   - Put `Implementation_Plan.md`, `Task.md`, and `Walkthrough.md` inside `docs/`.
3. **Create the `develop` Branch:**
   ```bash
   git add .
   git commit -m "docs: initialize project blueprint and agent guardrails"
   git push -u origin main
   git checkout -b develop
   git push -u origin develop
   ```
4. **Configure GitHub Branch Protection (in GitHub UI → Settings → Branches):**
   - Add rule for `main`: enable **Require a pull request before merging**, **Require status checks to pass**, and **Do not allow bypassing**.
   - Enable **Dependabot** and **Secret Scanning** under **Settings → Code security**.

---

## 3. Opening & Driving the Build in Antigravity IDE
1. Open the `certa-analytics` folder in **Antigravity IDE**.
2. Antigravity will automatically pick up `AGENTS.md` for project rules.
3. Work through `docs/Task.md` one section at a time using feature branches:
   ```bash
   git checkout develop
   git checkout -b feat/phase-0-scaffold
   ```
4. When prompting Antigravity IDE, reference specific tasks explicitly—for example:
   > *"Follow `AGENTS.md` and `docs/Implementation_Plan.md`. Implement Task 0.2 (Monorepo Scaffold) and verify with `ruff` and `pnpm typecheck`."*
5. Commit with Conventional Commits (`feat(api): ...`), push, open a PR into `develop`, and verify GitHub Actions CI passes.

---

## 4. Local Development Commands

### Backend (`apps/api`)
```bash
cd apps/api
cp .env.example .env
# Fill in DATABASE_URL (Neon dev branch) and JWT_SECRET
uv sync
uv run alembic upgrade head
uv run uvicorn app.main:app --reload --port 8000
```
- **API Docs:** `http://localhost:8000/docs`
- **Run Tests & Linter:**
  ```bash
  uv run ruff check .
  uv run pytest
  ```

### Frontend (`apps/web`)
```bash
cd apps/web
cp .env.example .env.local
# Set NEXT_PUBLIC_API_URL=http://localhost:8000
pnpm install
pnpm dev
```
- **Web App:** `http://localhost:3000`
- **Run Checks:**
  ```bash
  pnpm lint
  pnpm typecheck
  ```

---

## 5. Production Deployment (Zero Credit Card)

### Step A: Neon PostgreSQL (Free Tier)
1. Create a free project at **neon.tech** (Singapore region `ap-southeast-1` for lowest latency to Indonesia).
2. Create two branches: `main` (production) and `dev` (local development).
3. Copy the pooled `DATABASE_URL` (`postgresql+asyncpg://...`).

### Step B: FastAPI Backend on Coolify VPS (`sslip.io`)
1. In your **Coolify** dashboard, click **+ New Resource → Public Repository** (or connect via GitHub App) and select `certa-analytics`.
2. Set **Base Directory** to `/apps/api` and **Build Pack** to `Dockerfile`.
3. Under **Domains**, assign a free temporary HTTPS domain using your VPS IP, e.g.:
   `https://api-certa.<YOUR-VPS-IP>.sslip.io`
4. Under **Resource Limits** (critical for your shared 4 GB VPS):
   - **Memory Limit:** `512m`
   - **CPU Limit:** `0.5`
5. Under **Storages**, add a Persistent Volume:
   - Mount Path: `/data/files` (used by `StorageAdapter` for Excel uploads & generated reports).
6. Under **Environment Variables**, add:
   - `DATABASE_URL` (Neon prod)
   - `JWT_SECRET` (generate with `openssl rand -hex 32`)
   - `CORS_ORIGINS` (your Vercel frontend URL)
   - `STORAGE_PATH=/data/files`
   - `TELEGRAM_BOT_TOKEN`, `MAYAR_API_KEY`, `MAYAR_WEBHOOK_TOKEN` (as you reach Phase 1.4 & 1.6)
7. Deploy and verify `https://api-certa.<YOUR-VPS-IP>.sslip.io/health` returns `{"status": "ok"}`.

### Step C: Next.js Frontend on Vercel (Free Tier)
1. Import `certa-analytics` in **Vercel**.
2. Set **Root Directory** to `apps/web`.
3. Add environment variable:
   - `NEXT_PUBLIC_API_URL=https://api-certa.<YOUR-VPS-IP>.sslip.io`
4. Deploy. Update `CORS_ORIGINS` in Coolify with your new `*.vercel.app` URL and restart the API container.

---

## 6. Verification Checklist Before Public Launch
- [ ] `https://api-certa.<VPS-IP>.sslip.io/health` responds `200 OK` and container RAM stays under `350 MB` in Coolify metrics.
- [ ] Switching language between **Bahasa Indonesia** and **English** updates all navigation, charts, and validation messages cleanly.
- [ ] Creating a monitor triggers a real check and delivers a **Telegram Bot** alert when pointed at a failing URL.
- [ ] Completing a test **Mayar.id** QRIS payment upgrades the workspace plan via webhook.
- [ ] Uploading the sample automotive Excel sheet flags intentional price/missing-field anomalies and downloads a clean highlighted `.xlsx` report.
- [ ] Clicking **Interactive Demo Mode** loads the 125-outlet dataset without requiring login.

---

## 7. Phase 0 Environment Notes & Deviations (Linux Dev Machine)

Logged during Phase 0 foundation verification on local Linux:
- **Python 3.12 interpreter path:** On this host, `/usr/local/bin/python3` points to Python 3.9.21 ahead of `/usr/bin/python3.12` (3.12.3), while `uv` (`0.13.0`) is installed at `/home/robit/miniconda3/bin/uv`. Binding `apps/api/.venv` explicitly via `uv sync --python /usr/bin/python3.12 --all-groups` ensures deterministic Python 3.12.3 usage without relying on Conda's Python runtime.
- **`pnpm` activation:** `pnpm` was not yet active in `PATH`; activated `pnpm@10.11.0` using Node 22's built-in Corepack (`corepack enable pnpm && corepack prepare pnpm@10.11.0 --activate`), matching `packageManager` in `apps/web/package.json`.
- **Health check endpoint contract:** Canonical health telemetry is served at `GET /api/v1/health` (app metadata, async PostgreSQL connectivity + latency, process RSS vs. 512 MB cap, and storage backend). A root `GET /health` alias delegates to the same handler so Coolify probes and Section 5B URLs continue to work out of the box.
- **ESLint invocation in `apps/web`:** Next.js `15.5.31` emits a deprecation notice for `next lint`; `apps/web/package.json` invokes `eslint .` directly against `eslint.config.mjs` (`next/core-web-vitals` + `next/typescript`) for clean zero-warning CI runs.
- **Local Docker Compose & memory baseline:** `docker-compose.yml` provides offline PostgreSQL 16 + a `512m`-capped `certa-api` container (`apps/api/Dockerfile`, `ghcr.io/astral-sh/uv:0.13`, single Uvicorn worker). Verified locally with `GET /api/v1/health` returning `status: "ok"`, `database.status: "connected"` (~3–4 ms), `alembic current` connecting cleanly, and container memory at **58.28 MiB / 512 MiB** (74.42 MiB process RSS).
- **Phase 0 branch name:** Implemented Phase 0 foundation on `feat/phase0-foundation` branched from `develop` (created from `main`).
- **Production custom domains & Cloudflare Workers (`vinext`):**
  - **Database (Neon):** Project `certa-analytics` (`gentle-firefly-54868643`, Postgres 17, `aws-ap-southeast-1`) with `prod` (default) and `dev` branches.
  - **Backend (Coolify):** Service `certa-analytics-api` (`Dockerfile`, `/apps/api`, `512m` RAM / `0.5` CPU, `/data/files` volume) served at `https://api-certa.robitalhazmi.com` (Cloudflare DNS-only `A` → `34.128.118.155` + Let's Encrypt HTTPS).
  - **Frontend (Cloudflare Workers via `vinext`):** Because Cloudflare Pages only supports static Next.js exports (`output: "export"`), `apps/web` deploys to **Cloudflare Workers** (Free tier, full Next.js 16 SSR for `next-intl` cookies and future `/status/[slug]` SSR) via `vinext` + `cf` (`apps/web/vite.config.ts`, `apps/web/cloudflare.config.ts`) on `https://certa.robitalhazmi.com` with Workers Logs + Traces observability enabled. Redeploy with:
    ```bash
    cd apps/web && NEXT_PUBLIC_API_URL=https://api-certa.robitalhazmi.com pnpm run deploy:vinext
    ```