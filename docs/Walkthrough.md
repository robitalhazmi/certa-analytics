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