# Foundation verification · 2026-12-25

The three specialists worked concurrently on FE-01, BE-01 and QA-01. The
coordinator reviewed their source, sent the dialog and quota feedback back
to the frontend specialist, requested mobile coverage from testing, generated
the migrations and ran integration checks. OpenCode V2 resolved the `cto`
primary and three restricted worker profiles. `make agents` passed.

## Evidence

- `make setup`: Python and both Node projects installed from lockfiles.
- `make verify`: 26 Django tests on PostgreSQL and 12 Playwright checks passed.
  Includes mobile layout, cross-workspace reads and writes, session revocation,
  CSRF, concurrent quota enforcement, rollback and the call history workflow.
  UI quota threshold and rejection tests use controlled API responses.
- `CRM2_DB=sqlite make test`: 25 passed; the row-lock concurrency check
  requires PostgreSQL and was skipped.
- The OpenAPI document, workflow schema and Compose configuration validated.
  Docker was offline. The running demo and integration suite used native
  PostgreSQL 14.22 on macOS arm64, with separate data directories.
- Rerunning the seed command preserved both workspaces. In Chrome, signing
  out, reloading and signing in as Sam switched the visible data from 12
  Northstar leads to two Summit leads.

## Local measurements

| Measurement | Result |
| --- | --- |
| All production JS chunks, gzip | 76.9 KiB against a 200 KiB budget |
| Django process RSS after acceptance tests | 62.7 MiB |
| Seven sequential authenticated list reads via proxy | 7.59 ms median, 9.15 ms maximum |
| Warm list request with session, membership, rate meter and pagination | 5 SQL statements |
| Lead and latest 25 calls, excluding authentication and metering | 2 SQL statements |

The first metered request creates a counter and performs additional queries.
The local latency sample used six leads in Summit and a single client. It
does not establish production capacity. Frontend heap, sustained concurrent
load and hosted CI have not been measured.

## Scope

This is a local development release. Each user belongs to one workspace;
members of a workspace share lead access. The owner identifies who created
the lead. Role-based permissions, production account lifecycle, payments
and metering for future resources remain open. The three agents have separate
OpenCode tool permissions; see [isolation boundaries](../decisions/001-boundaries.md).

The learning roadmap is preserved. This release demonstrates the four
capabilities in step 011 and portions of phases 03–09, 12, 25 and 26. The
next review should define owner and manager permissions within a workspace.
