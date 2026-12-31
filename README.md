# app-template

Minimal web app starter (FastAPI + Postgres + `dbmate` + `uv`) designed for containerized, read-only root-FS deployments with automated zero-downtime migrations.

## Server Contract (any language/framework)
- **`Containerfile`** at repo root; no `VOLUME` (not in base image either).
- **Port `8000`** plain HTTP (reverse proxy terminates HTTPS).
- **`GET /health`**: returns HTTP `200` (no redirect) when app + DB are healthy.
- **`migrate`**: executable in image (no `ENTRYPOINT`), runs against live DB before cutover. Migrations must be backwards-compatible with the previous release (expand/contract; rollbacks do not undo migrations).
- **`DATABASE_URL`**: injected at runtime (least-privilege DML role for the app; DDL owner role for `migrate`).
- **Runtime constraints**: non-root (`nobody`), read-only root FS (`/tmp` is ephemeral tmpfs).

## Layout
```
app.py              FastAPI app
db/migrations/      plain SQL migrations (dbmate: -- migrate:up / -- migrate:down)
db/example-data.sql seed data for local dev
migrate             dbmate runner (lock_timeout=5s)
Containerfile       image build (uv + dbmate)
compose.yml         local Postgres + app stack
.env.example        local environment template
tests/              unit tests (TEST_DATABASE_URL) and Playwright E2E (E2E_BASE_URL)
```

## Local Dev & Verification
Quickest way to run locally with Postgres:
```bash
cp .env.example .env
docker compose up --build
```

Or run directly against any Postgres instance (`DATABASE_URL`):
```bash
# Migrate & seed
./migrate
psql "$DATABASE_URL" --file db/example-data.sql

# Run dev server
uv run uvicorn app:app --reload --port 8000

# Lint & unit tests (never touches DATABASE_URL directly)
uv run ruff check .
TEST_DATABASE_URL=$DATABASE_URL uv run pytest tests/test_app.py

# Browser E2E against a running server
E2E_BASE_URL=http://127.0.0.1:8000 uv run --with playwright pytest tests/test_e2e.py
```

## Release
Merge a PR into `main`. Roll back by reverting in a new PR.
