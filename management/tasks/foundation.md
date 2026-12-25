# Foundation release

| ID | Owner | Deliverable | State |
| --- | --- | --- | --- |
| CTO-01 | CTO | Repository, isolated agent profiles and contracts | Verified |
| FE-01 | frontend | Responsive lead list, details, call entry and usage | Verified |
| BE-01 | backend | Django API, scoped access, transactional limits and tests | Verified |
| QA-01 | testing | Independent HTTP, browser and latency checks | Verified |
| QA-02 | testing | Mobile viewport, keyboard dismissal, overflow | Verified |
| CTO-02 | CTO | Database, demo fixtures, build, integration and budget review | Verified |

Each worker receives the relevant fields from the v1 contract in its assignment.
Approval requires a working list → create → reload → call flow, a denied
cross-workspace request, quota checks and a build within the JS budget.

[Verification report and remaining work](../reports/foundation.md)
