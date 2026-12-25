# Lead review · fix/lead-integrity-and-review

Base: `feature/crm2-foundation` at `e1ea907`. The CTO owns integration, migrations,
policy, search benchmarks, the contract and the pull request. Reviewers decide
whether the behavior changes below are appropriate before merging.

| Task | Allowed edits | Acceptance criteria |
| --- | --- | --- |
| BE-02 | `backend/apps/leads/`, `backend/services/leads.py`, affected backend tests | One winning versioned edit; key-scoped lead and call retries survive concurrency and quota boundaries. |
| FE-02 | `frontend/src/` | Preserve a stale draft, support explicit reconciliation, retry the same intent safely and return to the last valid filtered page. |
| QA-03 | `testing/` test sources | Independent HTTP and browser coverage for conflicts, retries, pagination and roles. |
| CTO-03 | Integration, workspaces, migrations and tooling | Scope salesperson and manager access, measure indexed search at both plan sizes, publish evidence and request human review. |

Contract: lead responses include `version` (positive integer). PATCH requires
that version and changed fields; stale writes return `409 version_conflict`.
Lead and call creation accept an `Idempotency-Key` UUID. A matching replay
returns the same resource with 201; a changed payload returns `409
idempotency_conflict`. The UI always supplies keys. Unkeyed clients retain
independent POST behavior. Salespeople work on their own leads, managers
on any lead in their workspace. Inaccessible leads return 404.
