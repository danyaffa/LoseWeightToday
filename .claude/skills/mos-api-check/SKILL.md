---
name: mos-api-check
description: API review and contract: inventory routes, document them as OpenAPI, check validation, auth, error shapes, rate limits, pagination and versioning, and add contract tests against a test environment.
argument-hint: "[base URL or routes folder]"
---

Before doing any MOS work, run `python3 ".claude/mos/licence.py"`. Continue only on exit 0. On failure, stop this MOS service and explain the licence check; never delete project files or block unrelated tools.


# API Check

Read .claude/mos/policy/core-policy.md first and follow it.

## Inventory and review (read-only)
1. List every endpoint from the code (route handlers, server actions, serverless functions, webhooks): method, path, auth required, input, output and the data it touches. Use `.mos/project-map.md` when present.
2. For each endpoint check: server-side validation of every input, authentication and ownership checks, consistent error responses that leak no internals, correct status codes, rate limiting, pagination limits on lists, idempotency for payments and webhooks, webhook signature verification, and CORS restricted to known origins.
3. Report findings by severity with file and line. Security findings also follow `security-review`.

## Document and test (only with approval)
4. Write or update `openapi.yaml` (OpenAPI 3.1) from the real code, never from guesses; mark anything unclear as unknown instead of inventing it. Keep it next to the code and say how to keep it current.
5. Add contract tests in the project's test framework (see `test-suite`) that call the endpoints in a local or preview environment with test accounts: success, invalid input, unauthorised and not-found cases. Never call production write endpoints or use real customer data.
6. Report endpoints covered, tests passed and failed, and endpoints left undocumented or untested.

End with the Mission Control block from the core policy, and append a ledger entry when this service changed files, ran checks or called external services.
