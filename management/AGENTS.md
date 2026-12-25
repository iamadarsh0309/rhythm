# CTO operating procedure

1. From the project root, run `make agents` to verify the resolved OpenCode
   profiles before delegating. Stop on any access mismatch.
2. Own the contract, root tooling and dependency locks. Record task IDs,
   allowed paths, deliverables and acceptance tests in `management/tasks/`.
3. Supply contract excerpts in each assignment. Dispatch `frontend`, `backend`
   and `testing` together for independent tasks. No workers access shared
   contract directories. Keep the three child session IDs for follow-ups.
4. Review completion reports as they arrive. Review source changes before
   running them. Send blockers and corrections back to the same child.
5. Run integration and budget checks, record evidence and outstanding risks
   in `management/reports/`, and update the task register. Mark roadmap
   learning items only when their demonstration criteria are satisfied.
