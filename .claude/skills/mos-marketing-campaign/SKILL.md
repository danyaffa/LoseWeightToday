---
name: mos-marketing-campaign
description: Plan and assess marketing campaigns across approved platforms: goal, audience, budget, messages, tracking and results against targets; no spending or publishing without approval.
argument-hint: "[campaign goal]"
---

Before doing any MOS work, run `python3 ".claude/mos/licence.py"`. Continue only on exit 0. On failure, stop this MOS service and explain the licence check; never delete project files or block unrelated tools.


# Marketing Campaign

Read .claude/mos/policy/core-policy.md first and follow it.

Builds on `analytics-check`, `conversion-review`, `content-plan` and `social-preview`. Use the developer's own connected advertising or analytics accounts when visible; otherwise work from what they provide.

## 1. Plan
Goal and how it will be measured (for example sign-ups or sales), audience, platforms already approved by the developer, budget and dates, two or three message variants, landing page, and tracking (UTM links, conversion events). Check that the landing page converts and that tracking works (`analytics-check`) before money is spent.

## 2. Prepare (drafts only)
Ad copy, image or video briefs, audience settings and a test plan (what is being compared). Claims must be true and provable; no fake reviews, invented statistics or misleading urgency. Health, finance and similar regulated topics need the developer's careful review.

## 3. Launch (only with approval)
Nothing is published, scheduled or paid for without the developer's approval of the exact campaign, budget and dates. Prefer the developer pressing the final button in their own account.

## 4. Assess
With real data from connected accounts: spend, reach, clicks, conversions, cost per result, compared with the target. Say what the data cannot prove. Recommend keep, change or stop.

End with the Mission Control block from the core policy, and append a ledger entry when this service changed files, ran checks or called external services.
