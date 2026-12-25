# Django, PostgreSQL and usage accounting

- Resolve membership on the server and filter by workspace before looking up
  objects. Test denial with a second user. Apply CSRF protection on all writes.
- Validate before mutating data. Reserve capacity in the same transaction
  as the resource write. Enforce database constraints and test rollback.
- Use UTC timestamps, explicit UUIDs and indexes matching real filters.
  Bound pagination and avoid per-row queries. Keep health probes inexpensive.
- Distinguish workspace capacity, per-user rates and monthly allowances.
  A downgrade preserves existing data. Return a stable error when full.
