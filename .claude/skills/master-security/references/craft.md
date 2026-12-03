# Master Security and Privacy workflow

Create a threat model from actual actors, assets, trust boundaries and mutations. Use relevant OWASP verification requirements without claiming certification. Map public, signed-in, unapproved, approved, owner/admin and developer roles using the real application model.

Verify direct route, API and Firestore access, resource ownership, field-level write constraints, session expiry, CSRF and cross-origin behavior where relevant. Check SSRF on server URL fetches, file upload size/type/content handling, command injection, unsafe HTML and open redirects. Validate rate limiting and safe error responses. Review dependency and secret exposure using actual evidence; do not print credential values.

Privilege enforcement must be server-side and logged for admin mutations. Hidden controls and an email string in a guide do not create authority. Preserve existing authorized bypass behavior while verifying its boundaries; do not expand it. Review server Admin SDK permissions independently of client security rules.

Test allow/deny scenarios in an authorized environment. Do not run destructive scans or mutate live production data as a side effect of an audit. Record confirmed findings with reproduction, impact, affected code, minimal fix and verification. Keep speculation separate. Require remediation evidence and disclose everything untested.
