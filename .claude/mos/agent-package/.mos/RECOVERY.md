# Recovery

The agent only ever proposes changes on `agent/mos-*` branches as **draft** PRs. Recovery depends on how far a change got.

## 1. Not merged (branch / draft PR only)
Close the PR and delete the branch. Nothing reached the default branch or production. A Preview deployment of the branch may exist; it can be deleted in the hosting dashboard.

## 2. Merged, not yet deployed to production
Revert the merge on a new branch and merge that PR:
```bash
git switch -c revert-mos-<sha> origin/<default-branch>
git revert -m 1 <merge-commit-sha>     # or: git revert <commit-sha> for a squash merge
git push -u origin HEAD                # open a PR, review, merge
```
GitHub's PR page also offers a **Revert** button that does the same.

## 3. Merged and deployed to production
1. **Restore service first:** in Vercel, open the project → Deployments → the last known-good Production deployment → **Instant Rollback** (CLI: `vercel rollback <deployment-url>`). This switches traffic without a rebuild.
2. **Then fix the source:** revert the commit as in step 2. Otherwise the next production deployment reintroduces the change. Vercel keeps the rolled-back state until you promote or deploy again.
3. Confirm the reverted commit's own deployment is GREEN before resuming agent work.

## 4. Data
The agent is not permitted to run migrations or write application data, and it never receives the app's credentials. If any change could have affected stored data, restore from your database's own backups (for example Firestore managed export/import or point-in-time recovery) — this is an owner action.

## 5. Automatic recovery of a RED production deployment (agent 1.3.0)
- Triggered by Vercel's commit status on the default branch, or manually (Actions → MOS Agent → task `recover`).
- The tracking issue shows: **RED detected**, the redacted cause, attempts used (max 2), **fix proposed** (draft PR),
  **stopped after 2 attempts**, and **recovered GREEN** once production is green again.
- The agent never merges. Production returns to GREEN only after you merge the draft PR and Vercel deploys it.
- If recovery stopped: open the deployment in Vercel, read the full log, and fix it yourself or revert the
  last merge (section 3). Recovery attempts are branches named `agent/mos-recover-<commit>-<n>`; delete them when done.
- To turn recovery off: set `recovery.enabled` to `false`, or the emergency stop below.

## 6. Emergency stop
- Cancel the active run: Actions → run → **Cancel workflow**, or `gh run cancel <run-id>`.
- Stop future runs: set variable `MOS_ENABLED=no`, or `gh workflow disable mos-agent.yml`.
- Revoke credentials if misuse is suspected: delete or rotate `ANTHROPIC_API_KEY` and `VERCEL_TOKEN` in repository secrets; the built-in `GITHUB_TOKEN` expires with each job.
