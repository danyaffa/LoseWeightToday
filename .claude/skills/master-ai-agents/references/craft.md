# Master AI Agents and Automation workflow

Inspect the app's existing model/provider and tool integrations before changing them. Preserve the stack and use currently documented interfaces. Distinguish a skill's instructions from an executable tool, a background service and a separately authenticated commercial agent. Do not promise access or functionality based on installation alone.

Define structured inputs/outputs, tool schemas, identity, ownership, timeouts, retries, idempotency and failure recovery. Treat retrieved content and model-generated arguments as untrusted. Validate data at server boundaries and limit tool permissions. Keep provider keys server-side. Require actual authorization for external writes, sends, charges and account-scoped operations.

For tool workflows, record run IDs and terminal states. Bound context, calls and provider cost. Use evaluation cases for success, malformed output, denied tools, prompt injection, unavailable providers and empty results. Do not claim model quality or safety from a single example or mocked response. Capture redacted evidence and disclose nondeterminism.

Before adding a framework or service, check whether the existing implementation already supports the requirement. Use real connected services only after verifying their account and project. Keep deployment, security, backend and QA roles in the team for application changes.
