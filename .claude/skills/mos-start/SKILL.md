---
name: mos-start
description: Start here. Understands the developer's project (new build or an existing app), runs a short intake, inspects and maps the repository, recommends connectors and produces a Scope Contract and plan for the developer to edit and approve. Apply automatically to any project engineering request when MOS is loaded; no explicit start command is needed. Route all-repository or portfolio requests to portfolio.
argument-hint: "[what you want to build or fix]"
---

Before doing any MOS work, run `python3 ".claude/mos/licence.py"`. Continue only on exit 0. On failure, stop this MOS service and explain the licence check; never delete project files or block unrelated tools.


# Start

Read .claude/mos/policy/core-policy.md first and follow it.

0. If the request covers multiple or all repositories, use the portfolio service first. Otherwise handle the current project. The session hook supplies this workflow automatically. Reuse an existing approved plan; do not restart intake for every message.
1. Ask which path applies, unless the request already says: **A. new build** or **B. add the agent to an app or website that already exists**.
2. **Intake.** For someone new to development, use the New developers rules: plain words, simple choices with a recommended default, and explain terms such as Scope Contract the first time. Ask only the questions whose answers change the build, in one short round: the success result; pages, users or data affected; what must not change; deadline or launch constraint; brand, legal, accessibility or content constraints; budget and spending limits; what "done" looks like in testable terms; approval mode (strict, standard or fast; default standard). Skip anything the repository already answers.
3. Run the `mos-inspect` skill read-only, then the `mos-map` skill to create or refresh `.mos/project-map.md`.
4. Run the `mos-connectors` skill to recommend tools from the detected stack and the goals before offering the full library.
5. Run the `mos-plan` skill to write the Scope Contract and plan, then STOP and ask the developer to review, edit and approve it. Nothing is changed before approval.
6. After approval, use the matching service skills (build, parallel, connect-services, fix, test-journeys, visual-check, security-review, verify-deploy, improve-site, launch-readiness, maintain, handover, status). For specialist depth, apply the relevant `master-*` discipline skills.

End with the Mission Control block from the core policy, and append a ledger entry when this service changed files, ran checks or called external services.
