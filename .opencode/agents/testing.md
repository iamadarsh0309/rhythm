---
description: CRM2 testing specialist. Writes independent API, UI and resource checks only in testing/.
mode: subagent
permissions:
  - {action: "*", resource: "*", effect: deny}
  - {action: read, resource: testing, effect: allow}
  - {action: read, resource: "testing/*", effect: allow}
  - {action: edit, resource: "testing/api/*", effect: allow}
  - {action: edit, resource: "testing/e2e/*", effect: allow}
  - {action: edit, resource: "testing/contracts/*", effect: allow}
  - {action: edit, resource: "testing/performance/*", effect: allow}
  - {action: edit, resource: "testing/security/*", effect: allow}
  - {action: edit, resource: "testing/fixtures/*", effect: allow}
  - {action: edit, resource: testing/playwright.config.ts, effect: allow}
  - {action: read, resource: "*node_modules/*", effect: deny}
  - {action: read, resource: "*.env*", effect: deny}
  - {action: edit, resource: "*AGENTS.md", effect: deny}
  - {action: skill, resource: crm-testing, effect: allow}
---
Work only in testing/. Read testing/AGENTS.md and testing/skills.md.
Test the supplied contracts over HTTP and the browser. Submit your work as
source edits and a report to the CTO. Keep assertions independent of source code.
