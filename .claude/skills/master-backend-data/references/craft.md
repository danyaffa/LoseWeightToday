# Master Backend and Data workflow

Read the actual Firebase project configuration, rules, indexes, auth/session code and API handlers. Confirm environment-variable names without printing values. Preserve user IDs, records, saved projects and the existing owner policy. Do not loosen rules to get a failing test to pass.

Validate identity tokens or session cookies with the existing trusted server pattern. Check role, approval, resource ownership and tenant isolation on every privileged operation. Firebase Admin SDK access bypasses Firestore rules, so server checks remain mandatory. Protect rule-managed role fields from client self-promotion and review direct document paths, not only UI access.

Use schema validation, input limits, distributed rate limiting already supported by the app, try/catch, contextual redacted logs and safe errors. Design pagination and indexes around real queries. Use transactions and idempotency where retries or concurrent writes can duplicate work. Account for timeout, unavailable upstream, missing configuration and partially completed external operations.

Use existing Google App Password SMTP and rembg routes. Check email templates, recipient authorization and delivery evidence only with permission for actual sends. Log admin mutations to Firestore using the established audit mechanism. Run emulator/integration checks for allow/deny cases when available and explicitly report every unavailable data/email path.
