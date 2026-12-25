# CRM2

A local CRM built with React, TypeScript, Django and PostgreSQL. The first
workflow is finding a lead, opening its record and recording a call. Each
workspace has its own records, plan and usage limits.

## Run locally

Use macOS or Linux with `make`, `uv`, Node.js 22.12+ and npm. `uv` supplies
Python 3.13; the Makefile uses the pinned pnpm version through `npx`.

```sh
make setup
make dev
```

No `.env` file or Docker service is needed for the default local demo.
Open **http://127.0.0.1:5173**. The browser talks to `/api/v1/` via Vite;
Django listens on loopback port 8000. Set `CRM2_WEB_PORT` and `CRM2_API_PORT`
to change the ports. Ctrl+C stops the services. Restart after Python changes.
Only use fictional data in this demo.

The local launcher enables demo mode, migrates a dedicated database and seeds
the following accounts. The UI starts in Northstar. Sign out to try Summit.

| Username | Demo password | Workspace | Plan | Role |
| --- | --- | --- | --- | --- |
| alex | demo-local | Northstar | Free | Salesperson |
| sam | demo-local | Summit | Starter | Salesperson |
| jules | demo-local | Summit | Starter | Manager |
| casey | demo-local | Summit | Starter | Salesperson |

Salespeople see only their own leads; managers see the workspace's leads.
Existing memberships migrate to salesperson. Only a freshly seeded Summit
gets the two additional demo users. `make verify` always uses fresh data.

When `initdb` and `pg_ctl` are on `PATH`, the launcher starts a private
PostgreSQL cluster in `.local/postgres` with a user-only Unix socket. With
no PostgreSQL tools, it uses `.local/crm2.sqlite3`. To select a database
explicitly, use `CRM2_DB=postgres make dev` or `CRM2_DB=sqlite make dev`.
These databases are independent. Stop the demo before running maintenance
commands on the same PostgreSQL cluster. A new session key is generated on
each launch. The local launcher is for development only.

PostgreSQL needs `pg_trgm` (usually in the PostgreSQL contrib package).
The migration enables it if absent. On a restricted server, have a database
administrator enable the extension first. SQLite keeps the same substring
search without the PostgreSQL index.

### Optional container database

Export a unique `PGPASSWORD` to the shell. Compose starts a loopback-only
PostgreSQL instance with a persistent volume, separate from the native demo.

```sh
docker compose up -d --wait
CRM2_DB=compose make dev
docker compose down
```

Standalone Django reads process environment variables; see `.env.example`.
Keep `CRM2_DEMO` off outside local development and always supply a private
`CRM2_SECRET_KEY`. Never point the demo launcher at a production database.

## Verification

On macOS the launcher detects the standard Google Chrome installation.
Elsewhere set `CHROME_PATH` to a Chromium executable, or install Playwright's
browser with `testing/node_modules/.bin/playwright install chromium`.

```sh
make verify
```

This checks Python formatting and lint, runs TypeScript checks, builds the
frontend, enforces a 200 KiB gzipped JS budget, checks migrations, runs Django
tests, then exercises the production web build against a disposable seeded
API. It reports backend resident memory after testing. The disposable database
uses local PostgreSQL where available or SQLite, independently of Compose.

| Command | Purpose |
| --- | --- |
| `make test` | Django tests and migration drift check in isolation |
| `make check` | Python checks and test-suite type checking |
| `make build` | Type-check and build the web app, then measure JS |
| `make makemigrations` | Generate Django schema migrations |
| `make migrate` | Apply migrations to the local database |
| `make seed` | Migrate and create any missing demo workspaces |
| `make agents` | Verify resolved specialist permissions with OpenCode V2 |

## Development

Open OpenCode at the repository root. The project selects the `cto` primary
agent for new sessions. It coordinates `frontend`, `backend` and `testing`
subagents. Each has its own `AGENTS.md`, `skills.md` and scoped editing
permissions. The primary agent runs commands after reviewing changes.

- [Scope, isolation and handoffs](management/decisions/001-boundaries.md)
- [Task register](management/tasks/foundation.md)
- [Foundation verification report](management/reports/foundation.md)
- [Try the first workflow with two users](docs/first-workflow.md)
- [HTTP contract](contracts/v1.md) · [OpenAPI](contracts/openapi.yaml)
- [Usage policy](docs/limits.md) · [Plan catalog](backend/usage-limits.json)
- [520-step learning roadmap](CRM2_ROADMAP.md)
