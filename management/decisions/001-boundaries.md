# 001 · Integration and isolation

The primary CTO coordinates three OpenCode subagents. Each receives a copy
of its task's contract in its prompt. Only the CTO reads the contract directory,
changes dependency manifests or executes commands. A specialist's permissions
deny every tool first, then permit its skill, reads inside its workspace and
edits in explicit source paths. Search, shell, external directories, MCP and
child delegation remain denied. OpenCode loads the common instructions
and the worker's own guidance. Run `make agents` from the root to check
resolved profiles, allowed paths and source symlinks before assigning work.

This is tool-level isolation. No worker has a shell or a separate OS user.
The CTO must inspect code before exercising it: approved code and build
scripts run as the developer. To let workers execute untrusted code later,
provide separate isolated runners mounting only their own sources and no
host sockets, credentials or shared volumes. Do not relax the shell rule.

The React client and independent Playwright suite communicate with Django
over HTTP. Vite proxies `/api/` to keep browser cookies and CSRF same-origin.
PostgreSQL holds identity, workspace membership, records and usage. A single
application process and database are sufficient for this slice. Background
workers, caches and external providers are deferred.
