# Usage policy

`backend/usage-limits.json` is the plan catalog. Values are initial product
defaults, not paid offerings. Plans belong to workspaces. A user has a single
workspace in this release. The browser reads the effective plan and current
usage via `/api/v1/usage/`; it cannot supply a plan or select a tenant.

| Meter | Scope and reset | Behavior |
| --- | --- | --- |
| `users` | Workspace memberships, including disabled accounts | Check when allocating a seat |
| `leads` | Workspace record capacity | Check before creating a lead |
| `requests_per_minute` | Per authenticated user, each UTC minute | HTTP 429 on exhaustion; honor `Retry-After` |

Capacity stays consumed while the resource exists. A smaller plan can block
new allocations without hiding existing records. The catalog uses finite
integers. Zero disables an allowance. Do not accept a client-side usage count.

The remaining catalog entries reserve policy for later roadmap features:
contacts, active deals, pipelines, decimal bytes of storage and reports per
workspace; fields per object type; rows per import; email and automation runs
per workspace per UTC calendar month; concurrent jobs per workspace. They
have no associated feature endpoints yet. Add enforcement and tests with
each new write path. For periodic usage, charge a unique operation only once.
