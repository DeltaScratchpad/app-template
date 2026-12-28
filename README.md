# app-template

Starter web app (FastAPI + Postgres + `dbmate` + `uv`) for `small`'s auto-deploy pipeline. Merging to `main` builds `Containerfile`, runs `migrate`, starts the new image, and rolls back if `GET /health` fails.

## Server Contract (any language/framework)
- **`Containerfile`** at repo root; no `VOLUME` (not in base image either).
- **Port `8000`** plain HTTP (Caddy terminates HTTPS).
- **`GET /health`**: returns HTTP `200` (no redirect) within 60s when app + DB are healthy.
- **`migrate`**: executable in image (no `ENTRYPOINT`), runs against live DB before cutover (`<app>_owner` role). Must be backwards-compatible with the previous release (expand/contract; rollbacks do not undo migrations). No-op script if no DB.
- **`DATABASE_URL`**: injected at runtime (`<app>_app` DML-only role for the app; `<app>_owner` DDL role for `migrate`).
- **Runtime constraints**: non-root, read-only root FS (`/tmp` is ephemeral tmpfs), ~1 CPU / few hundred MB RAM, build ≤ 2 GB RAM / 30m / 3 GB image, `migrate` ≤ 10m.

## Layout
```
app.py              FastAPI app
db/migrations/      plain SQL migrations (dbmate: -- migrate:up / -- migrate:down)
db/example-data.sql seed data for local dev
migrate             dbmate runner (lock_timeout=5s)
Containerfile       image build (uv + dbmate)
.envrc              loads encrypted secrets via direnv (`use secrets`)
tests/              unit tests (TEST_DATABASE_URL) and Playwright E2E (E2E_BASE_URL)
```

## Local Dev & Verification
Run inside a dev VM/sandbox. Set `DATABASE_URL` to a dedicated dev DB (`devdb create`).

```bash
# Build, migrate, seed, run like production
podman build --tag app .
podman run --rm --read-only --env DATABASE_URL app migrate
psql "$DATABASE_URL" --file db/example-data.sql
podman run --rm --read-only --env DATABASE_URL --publish 8000:8000 app

# Lint & unit tests (never touches DATABASE_URL directly)
uv run ruff check .
TEST_DATABASE_URL=$DATABASE_URL uv run pytest tests/test_app.py

# Browser E2E against a running server (uses preinstalled Chromium on dev VMs)
E2E_BASE_URL=http://127.0.0.1:8000 uv run --with playwright pytest tests/test_e2e.py
```

## Release
Merge a PR into `main`. Roll back by reverting in a new PR.
