## Summary

<!-- Describe what this PR changes and which task from docs/Task.md it completes. -->

- Related task: `docs/Task.md` — Phase X.Y
- Branch target: `develop` (or `main` for release)

## Changes Made

-

## Verification Checklist

- [ ] Backend checks pass (`uv run ruff check .`, `uv run ruff format --check .`, `uv run mypy app tests`, `uv run pytest`)
- [ ] Frontend checks pass (`pnpm lint`, `pnpm typecheck`, `pnpm build`)
- [ ] Bilingual UI verified in **Bahasa Indonesia (`id`)** and **English (`en`)** (no hardcoded copy)
- [ ] Light mode (default) and Dark mode verified
- [ ] No secrets or `.env` files committed; `.env.example` updated if new env vars were added
- [ ] Backend memory stays well below the **512 MB** Coolify container limit
- [ ] `docs/Task.md` updated for completed items

## Screenshots / Logs

<!-- Paste relevant command output or UI screenshots if applicable. -->
