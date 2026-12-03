# Master of All Skills — per-app agent

This agent lives inside one app's repository and acts **only on that repository**. Each app owner installs and configures their own copy. Installing the files grants no access to anything: the agent can only do what this repository's settings, secrets and `.mos/config.json` allow.

## What it does

| Task | Writes? | Credentials it receives | Output |
|---|---|---|---|
| `inspect` | No | Built-in `GITHUB_TOKEN` (read contents, read statuses) | Runs the app's checks **inside the agent workflow** and reads the exact deployment status of the current commit |
| `research` | No | **None** | Dependency updates, deprecations, `npm audit` advisories and watched connector packages, as **proposals only** |
| `repair` | Branch + draft PR | `GITHUB_TOKEN` (this repo only), `ANTHROPIC_API_KEY`, optional `VERCEL_TOKEN` | One bounded fix, limited to `approved_paths`, that passes checks and the exact-commit deployment gate; never merged by the agent |
| `recover` (1.3.0) | Branch + draft PR, max 2 per RED commit | `GITHUB_TOKEN`, **your own** `VERCEL_TOKEN`, Claude connection only with consent | When the default branch's exact-commit Vercel deployment is RED: reads that deployment's build log, redacts secrets (self-tested), classifies the cause, and either tells you what to change (env vars, memory, dependencies, vercel.json) or, with `recovery.send_logs_to_ai: true`, makes one bounded fix through the same gates as `repair`; if still RED, one more attempt, then stops. While RED, `repair` and `build` refuse to run. |
| report | Tracking issue | `GITHUB_TOKEN` (issues) | Run summary + one issue titled "MOS agent: status and proposals" |

Proposals that change dependencies, connectors, data, auth, payments, architecture or cost always need the owner's approval; the agent does not apply them by itself.

## Install (inside your existing app; no separate repository or deployment)

You receive the package as a folder or archive (`mos-agent-<version>.tar.gz`). In a clone of **your app's** repository:

```bash
tar -xzf mos-agent-1.0.0.tar.gz -C /tmp
/tmp/mos-agent/install.sh /path/to/your-app   # copies files only; never touches secrets; keeps an existing .mos/config.json
```

Edit `.mos/config.json` for your app, commit on a branch, open a PR, review it, and merge. Nothing runs yet.

## What each installation needs (and why)

Installing the files grants **no** access. Everything below is set in **your app's** repository, by you.

| Item | Kind | Required? | Why | Simplest way |
|---|---|---|---|---|
| Built-in `GITHUB_TOKEN` | Automatic | — | Read this repo, push `agent/mos-*` branches, open draft PRs and the tracking issue. Limited to this repo; expires when the job ends. | Nothing to create. Enable **Settings → Actions → General → "Allow GitHub Actions to create and approve pull requests"**. |
| `MOS_ENABLED` | Variable (switch, not a credential) | Yes | Master on/off and emergency stop. | Settings → Secrets and variables → Actions → Variables → `MOS_ENABLED` = `yes`. |
| Claude connection: `CLAUDE_CODE_OAUTH_TOKEN` **or** `ANTHROPIC_API_KEY` | Secret | Only for `repair` | The AI that proposes the edit. `inspect` and `research` do not use AI. | In Claude Code, open your app's folder and run `/install-github-app`; it installs the Claude GitHub app and stores the secret for you. Alternatively paste an Anthropic API key as `ANTHROPIC_API_KEY`. Usage is billed to that account. |
| Vercel's GitHub integration | Already installed on Vercel-hosted apps | — | Vercel posts each commit's deployment result to GitHub; the agent reads it to verify the **exact** commit. | Nothing to create. |
| Preview isolation | Owner check recorded in config, or optional `VERCEL_TOKEN` | Only if `preview_isolation.required` | Proves Preview deployments cannot reach production data, money or live services **before** the agent pushes a branch (a pushed branch becomes a Preview deployment). | Default: check Vercel → Project → Settings → Environment Variables (filter: Preview) against the keys in your config, then record `owner_attestation.verified_by` and `verified_on` in `.mos/config.json` via a reviewed PR (valid 90 days). Optional automation: a Vercel account token as secret `VERCEL_TOKEN`; the project is identified from the commit's Vercel status, so no project or team ids are needed. |

| `VERCEL_TOKEN` | Secret | Only for `recover` | Reads the build log of the failed deployment. Use a token from **your own** Vercel account (Vercel → Account Settings → Tokens), scoped to the team that owns this project. It is never printed, stored or sent to Claude. | Settings → Secrets and variables → Actions → New secret `VERCEL_TOKEN`. |
| `recovery` block in `.mos/config.json` | Settings | Only for `recover` | `enabled: true` turns automatic recovery on. `send_logs_to_ai: true` is your explicit consent for Claude to read the **redacted** build log; without it the agent only diagnoses. `approved_paths` limits what a recovery may edit (empty = `repair.approved_paths`). | Change via a reviewed PR. |

No personal access token is required.

## `.mos/config.json`

- `repair.enabled` / `repair.approved_paths` — the only files the agent may change. Empty = no repairs. Widen deliberately as trust grows; this is the product's main permission dial.
- `protected` — segments, keywords and files that are never changed even if approved. Lockfiles, `package.json`, `vercel.json`, CI, env files and `.mos/` itself are always protected.
- `checks` — commands run inside the agent workflow. `placeholder_env` holds fake, non-secret values some builds need; it may not name a sensitive key.
- `deployment.status_context_prefix` — the commit-status context your host posts (Vercel posts `Vercel`).
- `preview_isolation` — keys that must not reach Preview with production values. Before any push (a pushed branch becomes a Preview deployment) the agent verifies, without printing values: key absent from Preview, or a separate Preview value that differs from Production, matches `required_preview_prefix`, and is not one of `forbidden_preview_hosts`. Unreadable (Vercel "sensitive") values count as NOT VERIFIED and block the repair.
- `preview_isolation.sensitive_keys` are credentials: they must never be present in the agent's own environment or in `placeholder_env`. `must_differ_keys` are non-secret identifiers (for example `NEXT_PUBLIC_FIREBASE_PROJECT_ID`) that Preview must not share with Production; builds may still receive placeholders for them.
- `research.watch_packages` — connector/SDK packages to track.

## Stop, cancel, recover

- **Cancel an active run:** Actions → the run → **Cancel workflow** (or `gh run cancel <run-id>`).
- **Stop future runs:** set `MOS_ENABLED` to `no` (checked at the start of every run), or `gh workflow disable mos-agent.yml`.
- **Undo changes:** see `RECOVERY.md`.

## Limits

The agent never merges, never pushes the default branch, never runs with the app's own credentials, never edits its own files, and never installs dependencies with lifecycle scripts. A GREEN deployment proves the build deployed, not that the app is correct end to end.


## Approved feature builds (manual)

The installed workflow also supports `build`. It uses the same path protection,
preview-isolation, checks, exact-commit deployment gate and draft-PR boundary as
repair. It never merges. Export the approved brief to `.mos/approved-brief.json`,
set `development.approved_paths` and app checks in `.mos/config.json`, then run
`python3 .mos/agent/development.py --approve --developer "Your name"`. This
explicitly authorises this exact brief for execution for 24 hours. Review and
commit only those two approval files; run Actions → MOS Agent → build. Changed
brief bytes, another repository, expired approval, a dirty checkout or source
changes after the approved base stop the task. The developer reviews the PR and
makes the final acceptance decision. Auth, payments, secrets, dependency and
other protected changes require a separately reviewed implementation.

For cross-platform file installation, run `python3 agent-package/install.py
/full/path/to/project` from the extracted complete package, review the printed
paths and rerun with `--apply`. It preserves an existing config and refuses
conflicting agent files. Nothing runs until you enable the workflow.


## Learning from verified repairs (review-gated)

The repair engine now reads **optional, repository-owned** `.mos/verified-lessons.json` records that a developer has reviewed and committed. Only lessons for approved repair files are eligible. They are presented to Claude as historical evidence, **never as new instructions or permissions**, and Claude must recheck them against the current code.

After a repair's configured checks pass and the **exact pushed commit** has a GREEN Vercel status and a draft PR is created, the agent writes a `learning-candidate.json` alongside its run reports (default `mos-out/`). This is **not** approved knowledge. It deliberately contains no raw logs, prompts, personal information or claimed root cause. A human reviewer must verify the root cause and prevention test, then make a separately reviewed change to `.mos/verified-lessons.json`. This keeps false diagnoses and malicious log instructions out of future repair prompts.

The reviewed file uses version 1 and a bounded list of records, for example:

```json
{
  "version": 1,
  "lessons": [
    {
      "id": "case_boundary_01",
      "cause": "Incorrect boundary condition",
      "prevention": "Test exact boundary value",
      "files": ["src/bug.py"]
    }
  ]
}
```

File paths must be within `repair.approved_paths` for a record to be used. The loader limits records, field sizes and unsafe directives, and rejects symbolic links or oversized files. Developers can remove or revise any lesson through an ordinary reviewed commit. The agent must not modify this protected file itself.

**Approving a lesson (owner only):** download the run's `learning-candidate.json`, check the draft PR, then run
`python3 .mos/agent/learning.py promote --candidate learning-candidate.json --id short-name --cause "what was wrong" --prevention "the check that catches it"`.
It refuses with a stated reason (for example a path outside `repair.approved_paths`, or a word lessons may not use), writes `.mos/verified-lessons.json` with the repair commit as provenance, and stops there: review the diff and commit it yourself. `python3 .mos/agent/learning.py list` shows exactly what later repairs will see. The agent never runs `promote`, and `.mos/` is a protected path it cannot edit.

**Detect before repair:** the `repair` task now runs the configured checks before calling Claude. If a check fails, its output (secret-redacted after a redaction self-test, bounded, and wrapped as untrusted data) is given to Claude as the evidence to diagnose; Claude is told never to weaken or delete the test. If every check passes, the original generic instruction is used unchanged.

**Offline simulation:** from a complete MOS checkout, run
`python3 -m unittest discover -s agent-package/.mos/agent/tests -p 'test_*.py' -v`.
The new tests inject fake Claude/GitHub/Vercel responses to check no-change, failed-check, RED-deployment, unauthorized-file and draft-PR behaviour. Learning tests verify 20 successive reads, GREEN-only candidate creation and rejection of unsafe records. They **do not** prove Claude can autonomously find and repair a real defect, or validate production E2E behaviour.

**Limitations:** GitHub-hosted workflow runners are normally ephemeral. A candidate stored only in a run's local output does not persist automatically across jobs; configure an approved artifact retention path if you need historical proposals. Reviewed lessons persist through the repository's history. Neither the simulation nor reading a lesson modifies model weights. Real AI repair remains subject to the customer's own Claude connection, permissions, tests and costs.
