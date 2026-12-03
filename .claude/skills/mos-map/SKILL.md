---
name: mos-map
description: Create or refresh the living project map (.mos/project-map.md): routes, components, API endpoints, data collections, security rules, environment variable names, integrations, deployment targets and their dependencies, pinned to the current commit. Read-only on code.
---

Before doing any MOS work, run `python3 ".claude/mos/licence.py"`. Continue only on exit 0. On failure, stop this MOS service and explain the licence check; never delete project files or block unrelated tools.


# Map

Read .claude/mos/policy/core-policy.md first and follow it.

Read-only on application code; writes only `.mos/project-map.md`.
1. Record the current commit (`git rev-parse HEAD`) and date at the top.
2. Map, with file paths: pages/routes; shared components and layouts; API endpoints and server actions (method, auth required, data touched); data stores and collections/tables with the code that reads and writes each; security rules and policies; environment variable **names** only (never values) and where each is read; external integrations; background jobs and schedules; deployment targets and config; tests and which areas they cover.
3. Add a dependency table: for each data collection, API and integration, which routes and components depend on it.
4. Mark each entry observed (file) or inferred. List unknowns.
5. If a previous map exists, report the **drift**: what was added, removed or changed since its recorded commit.
6. Show the developer the summary and the drift; suggest committing the map so later changes can check impact against it.

End with the Mission Control block from the core policy, and append a ledger entry when this service changed files, ran checks or called external services.
