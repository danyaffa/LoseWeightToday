---
name: mos-test-suite
description: Unit, integration and API tests in the project's own test framework: find untested risky code, write real tests, repair failing or flaky tests and report coverage; never fake, skip or weaken a test to make it pass.
argument-hint: "[area, file or failing test]"
---

Before doing any MOS work, run `python3 ".claude/mos/licence.py"`. Continue only on exit 0. On failure, stop this MOS service and explain the licence check; never delete project files or block unrelated tools.


# Test Suite

Read .claude/mos/policy/core-policy.md first and follow it.

Browser journeys belong to `test-journeys`; this service covers code-level tests.

1. Detect the test setup from the repository (package.json scripts, `vitest`, `jest`, `node:test`, `pytest`, `go test`, `cargo test`, Playwright component tests). Run the existing suite once and record the exact command, pass, fail and skip counts. No framework: propose the one that matches the stack and wait for approval before adding it.
2. Rank what to test by risk, using `.mos/project-map.md` when present: authentication and permissions, payments, data writes, input validation, API routes, then pure logic. Read the code before writing a test for it.
3. Write tests that check behaviour through public interfaces, including failure paths (invalid input, unauthorised user, missing record, provider error). Mock only external services at the boundary; never mock the code under test. Use fixtures with fake data, never real customer data or live keys.
4. Prove each new test can fail: break the behaviour temporarily (or reason exactly why the assertion would fail), see it fail, then restore. Report any test that could not be shown to fail.
5. Failing tests: decide whether the code or the test is wrong, with evidence. Fix the code when the test describes the intended behaviour; change the test only when the requirement changed, and say so. Flaky tests: reproduce with repeated runs (for example 20), find the cause (time, ordering, shared state, network) and fix it; never add blind retries or `skip`.
6. Run the whole suite again. Report: tests added, tests changed and why, before and after counts, coverage when the tool reports it (never estimate coverage), and the risky areas still untested.

End with the Mission Control block from the core policy, and append a ledger entry when this service changed files, ran checks or called external services.
