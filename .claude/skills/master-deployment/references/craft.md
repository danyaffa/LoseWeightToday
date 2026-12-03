# Master Deployment and Operations workflow

Read the actual Git remote, branch, SHA, deployment project link, build root and environment. Preserve unrelated uncommitted work. Do not guess an organization repository or deployment target. Use existing GitHub-to-Vercel deployment behavior; add no GitHub CI unless requested.

Apply the core exact-commit write gate literally. Immediately check Vercel after every source write and do not make a second write until the resulting exact commit is green. If no deployment exists for uncommitted code, do not cite an older green SHA. Commit/push as needed without another source edit and report a concrete block when the gate cannot be satisfied.

Inspect build logs and runtime errors without exposing secrets. Check variable names and scope, domain/redirect behavior, caching, source maps and service health as relevant. Never disable protection or create a bypass secret as a routine test shortcut. Use authorized access and record inaccessible previews honestly.

Review diff, dependencies and validation before commit. Push only the task branch and prepare a concrete PR; do not merge or promote production unless authorized. Record deployment ID, exact SHA, environment and status. Keep rollback instructions tied to a known previous release and test the affected live paths separately where access allows.
