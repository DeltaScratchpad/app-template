# app-template

A small web app to start from: Python (FastAPI), a Postgres database, and a container image. It's meant for a server that builds the image itself from the `main` branch, updates the database, starts the new version, and goes back to the previous one if it doesn't become healthy.

It counts its visits, to show that everything works. Replace that with your own app.

## What the server expects

Any language or framework will do, as long as the repo keeps to this:

| | |
|---|---|
| `Containerfile` | At the top of the repo. It builds the whole app |
| Port 8000 | Where the app answers, with plain HTTP. The server adds HTTPS |
| `GET /health` | Answers with status 200, not a redirect, when the app works, its database included, within a minute after the start. If it doesn't, the previous version comes back |
| `migrate` | A command in the image that brings the database up to date. It runs before the new version starts, while the old one is still in use. Only for an app with a database |
| `DATABASE_URL` | The database's address, as an environment variable. The app gets a login that can only read and change data. `migrate` gets one that can change tables |

The app runs without any special rights, and can only write to `/tmp`. Files there are gone after a restart, so keep everything in the database.

**Going back to a previous version doesn't undo changes to tables.** So make changes that the previous version can live with: add a column first, and remove the old one in a later release.

## What's in it

```
app.py             the app
db/migrations/     changes to the tables, as plain SQL. dbmate runs each one once
migrate            runs them
Containerfile      builds the image
pyproject.toml     the Python packages. uv.lock has the exact versions
tests/             the tests
```

## Work on it

You need [uv](https://docs.astral.sh/uv/), and Podman or Docker. For an app without a database, leave out `DATABASE_URL`.

Run the tests. With `DATABASE_URL` set to a database for development that `migrate` has run on, they use it. Without it, the test that needs one is skipped:

```bash
(
  uv run ruff check .
  uv run pytest
)
```

Run it the way the server does, with `DATABASE_URL` set to a database for development:

```bash
(
  set -e
  podman build --tag app .
  podman run --rm --read-only --env DATABASE_URL app migrate
  podman run --rm --read-only --env DATABASE_URL --publish 8000:8000 app
)
```

Then open `http://localhost:8000`.

To change the tables, add a file to `db/migrations`. Its name starts with the date and time, such as `20260131120000_add_notes.sql`, and it has a `-- migrate:up` and a `-- migrate:down` part, like the one that's there.

## Release it

Merge a pull request into `main`. To undo a release, revert it in another pull request.
