---
name: mos-privacy-requests
description: Handle people's privacy requests correctly: find all their data, prepare an export, correct or delete it across database, files, logs, email and third-party services, and record what was done.
argument-hint: "[request type: access, correction, deletion]"
disable-model-invocation: true
---

Before doing any MOS work, run `python3 ".claude/mos/licence.py"`. Continue only on exit 0. On failure, stop this MOS service and explain the licence check; never delete project files or block unrelated tools.


# Privacy Requests

Read .claude/mos/policy/core-policy.md first and follow it.

Builds on `privacy-check`, `audit-trail` and `data-safety`. Privacy laws (for example the Australian Privacy Act, GDPR) set deadlines and rules; MOS does not give legal advice.

## 1. Verify the requester
Confirm the person is who they say they are through the account's own verified email or sign-in, never by sending data to an unverified address.

## 2. Find the data
Map everywhere personal data lives: database collections, file storage, sign-in records, logs, backups, email and support tools, analytics, payments and other services. Save this map in `.mos/data-map.md` for next time.

## 3. Prepare the action (only with approval)
- **Access:** an export in a readable format, excluding other people's data and internal secrets.
- **Correction:** the exact fields to change.
- **Deletion:** what will be deleted, what must be kept by law (for example tax or health records) and why, and how backups expire.

## 4. Do it and record it
Run the approved action, check it worked, ask third-party services to delete where needed, and write an audit entry: request, date, what was done and by whom. Draft the reply to the person for approval.

End with the Mission Control block from the core policy, and append a ledger entry when this service changed files, ran checks or called external services.
