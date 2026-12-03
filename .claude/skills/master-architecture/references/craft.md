# Master Architecture and Platforms workflow

Map the current router, server/client modules, auth/session helpers, shared UI, data ownership and external integrations. Read package.json and the lockfile and determine actual framework versions before applying guidance. Reuse the existing architecture and avoid blanket migration to another router or provider.

For each change, define the trigger, desired behavior, route/API/data boundaries, role matrix, failure cases, latency expectations and rollback. Keep browser bundles free of secrets and privileged server imports. Place authorization at the data/action boundary; a layout redirect is not sufficient. Avoid duplicate data fetching and unnecessary client hydration using guidance appropriate to the installed version.

For scale, measure actual bottlenecks and model query, pagination, transaction, cache and external API behavior. Distinguish user-scoped and public cached data. Never cache private content under a shared key. Choose the smallest compatible change; introduce no new services without authorization. Define idempotency, concurrency and retry semantics for operations that can be repeated.

Deliver a concise architecture decision and an affected-route/test matrix. Verify the implementation against that decision instead of treating diagrams as proof of working behavior.
