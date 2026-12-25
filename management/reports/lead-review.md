# Lead review verification

`make verify` passed locally: 31 Django tests on PostgreSQL and 16 Playwright
HTTP/browser checks. This includes two connections racing for the last lead
slot with one request key, logging the same call, and then attempting to save
the same lead version. Only one edit committed. The browser regression uses
a controlled 26-lead API to check draft reconciliation and filtered pagination.

`CRM2_DB=sqlite make test`: 29 passed, two PostgreSQL locking tests skipped.
A separate upgrade from the foundation schema preserved an existing lead,
call and owner, initialized version 1 and defaulted the membership to salesperson.
Production JS was 77.4 KiB gzipped (budget 200 KiB).

## Selective substring search

On local macOS PostgreSQL, a manager searched for `lead47123@` in one fictional
workspace, with emails `leadN@example.test`. After `VACUUM ANALYZE`, one
warm-up and five sequential Django test-client reads gave these medians:

| Workspace leads | Median | SQL statements |
| ---: | ---: | ---: |
| 50,000 | 2.56 ms | 5 |
| 250,000 | 4.67 ms | 5 |

Both the count and page query plans used `lead_search_trgm` at both sizes.
This measures a selective single-client read, not common short searches,
concurrent throughput, or the index's write cost.

## Decisions to review

- Existing API clients must send `version` on PATCH. On conflict, the user
  can discard their draft or reapply only changed fields and explicitly save.
- Existing memberships become salespeople. Managers must be assigned explicitly.
- Retry keys are optional for API compatibility. The browser retains one key
  for the current form intent; a page reload or closing the form ends it.
