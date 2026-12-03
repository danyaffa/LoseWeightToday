# Website implementation and audit workflow

## Establish scope and evidence

Read repository guidance, package.json, lockfile, route tree, Firebase config and rules, middleware, auth/session helpers, admin authorization and Vercel project configuration. Inspect referenced imports, API callers and shared components before editing. Read git diff and identify unrelated dirty files. Use existing scripts and the locked package manager; do not silently install or upgrade dependencies.

Create a concise plan with acceptance criteria, affected routes, data writes, role checks, visual constraints and rollback. Work autonomously inside the authorized scope. Ask only for genuinely missing decisions or access. Do not add paid services, publish a site or change hosting merely to use this skill.

## Architecture and implementation

Map public, signed-in, unapproved, approved, owner, admin and developer behavior using the actual role model. Verify direct route and API access as well as visible UI. Preserve the existing authorization policy rather than granting roles based on an email in this package.

For APIs, validate method, content type, input sizes/types and required environment configuration. Reuse the actual rate-limit mechanism; do not invent an in-memory limiter as a distributed production guarantee. Verify identity tokens/session cookies server-side as appropriate. Enforce tenant/resource ownership, use transactions for concurrent critical writes and handle retries idempotently. Keep logs contextual and redact sensitive data. Return safe errors. Review cross-origin and CSRF handling for cookie-based mutations. Do not add new endpoints unless required by the authorized change.

For Firestore, remember that Admin SDK access bypasses security rules: server authorization remains necessary. Test rules and tenant boundaries with the available emulator or authorized test environment. Check reads, writes, indexes, pagination and denied states; never loosen rules to make a feature pass.

For email, use the existing SMTP integration and Google App Password configuration. Validate required variable names without logging values. Do not send test messages to real recipients unless authorized. If no delivery test was run, state that.

## Design and presentation

Reuse the established design tokens, fonts and component library. If new design work is requested, compare two concrete directions against the audience and reference material, then choose a coherent direction without requiring an unnecessary approval round. Do not redesign an existing application as a side effect of a functional fix.

Specify hierarchy, alignment, whitespace, heading lengths, image treatment, form labels and primary actions. Test at representative 360, 768 and 1440 pixel widths, plus content-driven breakpoints. Check navigation, overflow, long names, localization, touch targets and 200 percent zoom. Verify contrast, accessible names, keyboard order, visible focus, dialogs and reduced motion. Use licensed or user-supplied assets and accurate business content.

## Integrate external work

Select one implementation destination for each task. Prefer the current Next.js repository. Use Figma for design context; use Builder for an authorized compatible code workflow. Treat Framer and Webflow as separate site destinations unless an explicit integration is approved. Review v0 drafts through a normal diff. Do not copy proprietary product internals or imply that their subscriptions are included.

Before any external mutation, verify account, organization, project, branch and authorization. Start with a read-only listing. Inspect the tool's actual schema and official docs rather than guessing calls. For asynchronous runs record the run ID, poll until success/failure, and review the returned changes before release. Do not run conflicting builders against the same branch simultaneously.

## Verification evidence

Keep an audit table: area, route/file, role/environment, check, result and evidence. Include pages, links, buttons, forms, logins, dashboards, owner admin, API routes, imports, TypeScript, build, dependencies, Firebase Auth, Firestore, SMTP, external services, responsive states and Vercel. Mark anything inaccessible as BLOCKED or NOT RUN.

Run relevant existing lint/type/build/test commands. Add tests only when they prove meaningful behavior. Exercise success, validation failure, unauthenticated/forbidden, missing config, rate limiting, network failure, duplicate submission, session expiry and empty/loading states as relevant. Check browser console and requests in the tested environment. Capture exact URLs and commit SHA without secrets. For a broad audit, inventory every relevant route and role; a few screenshots do not prove full coverage.

## Release

Review diff and lockfile for accidental changes and exposed secrets. Commit only intended files to a task branch and push using the configured remote. Track the Vercel deployment for that exact SHA until READY or a concrete block. Create/update the PR with problem, final behavior and actual validation. Do not merge unless requested. Never call a PR ready to merge when required checks are blocked or unknown. Provide a concrete handoff block when remote access is unavailable.
