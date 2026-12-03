---
name: mos-performance-profiler
description: Find why the app is slow inside: slow API routes, database queries, missing indexes, heavy server rendering, cold starts and large client bundles, with measurements before and after.
argument-hint: "[slow page, route or symptom]"
---

Before doing any MOS work, run `python3 ".claude/mos/licence.py"`. Continue only on exit 0. On failure, stop this MOS service and explain the licence check; never delete project files or block unrelated tools.


# Performance Profiler

Read .claude/mos/policy/core-policy.md first and follow it.

Builds on `speed` (page load from outside) and `load-test` (capacity). This service looks inside the app.

## 1. Measure first
Reproduce the slowness with numbers: route timings from logs or the hosting dashboard, server timing, the browser's network panel, and bundle size reports (for example the framework's bundle analyser). Use a preview or local build, never guesses.

## 2. Find the cause
Common causes to check:
- queries without indexes, or reading whole collections;
- N+1 requests in a loop;
- sequential awaits that could run in parallel;
- missing caching of data that rarely changes;
- large libraries shipped to the browser;
- images that are not optimised;
- slow third-party scripts;
- cold starts of serverless functions;
- work done on every request that could be done once.

## 3. Report
Each finding with the measurement, the file and line, the expected gain and the effort. Rank by user-visible gain.

## 4. Fix (only with approval)
One change at a time through `fix`, then measure again the same way and show before and after. A gain that was not measured is NOT VERIFIED.

End with the Mission Control block from the core policy, and append a ledger entry when this service changed files, ran checks or called external services.
