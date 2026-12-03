---
name: mos-compliance-evidence
description: Assemble an evidence pack for a privacy or regulatory review (for example Australian Privacy Principles, GDPR, HIPAA or SOC 2 style checks): what each control is, where it is, and proof it works.
argument-hint: "[framework or review]"
---

Before doing any MOS work, run `python3 ".claude/mos/licence.py"`. Continue only on exit 0. On failure, stop this MOS service and explain the licence check; never delete project files or block unrelated tools.


# Compliance Evidence

Read .claude/mos/policy/core-policy.md first and follow it.

Builds on `privacy-check`, `legal-pages`, `audit-trail`, `firebase-audit`, `data-safety` and `secret-scanner`. MOS gathers evidence; it does not give legal advice or certify compliance. A qualified person makes the final judgement.

## 1. Scope
The framework or questionnaire, the systems in scope, and the data involved (personal, health, payment).

## 2. Map controls to evidence
For each requirement: the control in plain words, where it is implemented (file, setting, policy, provider), and the evidence. Evidence can be a passing test, a configuration screenshot or export, a log sample with personal data removed, a policy document, or a provider certificate.

Typical areas: data inventory and where data is stored (including overseas transfers), access control, encryption, backups and restore drills, logging and audit trails, incident response, data subject requests (`privacy-requests`), vendor list, and retention.

## 3. Find gaps
Requirements without evidence are marked GAP, never assumed met. For each: the risk and the smallest fix, routed to the right MOS service.

## 4. Deliver
An evidence index (`.mos/compliance/<framework>-<date>.md`) with links to each item, and a gap list in priority order. Never include secrets or customer data in the pack.

End with the Mission Control block from the core policy, and append a ledger entry when this service changed files, ran checks or called external services.
