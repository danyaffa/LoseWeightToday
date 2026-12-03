---
name: mos-business-analytics
description: Combine conversion, revenue and engagement data from your own connected sources into one plain report: what changed, why it probably changed, and what to do next.
argument-hint: "[question or period]"
---

Before doing any MOS work, run `python3 ".claude/mos/licence.py"`. Continue only on exit 0. On failure, stop this MOS service and explain the licence check; never delete project files or block unrelated tools.


# Business Analytics

Read .claude/mos/policy/core-policy.md first and follow it.

Builds on `analytics-check` (are the numbers trustworthy?) and `cost-watch`. Uses the developer's own connected analytics, payments, CRM or database exports; never invents numbers.

## 1. Question and sources
Start from a business question (for example "why did sign-ups drop last week?"). List the sources needed and check each one is connected and tracking correctly (`analytics-check`). Missing data is reported as missing.

## 2. Gather
Pull the figures for the period and a comparison period: visitors, sign-ups, conversion rate, paying customers, revenue, refunds, retention, and engagement with key features. Keep personal data out of the report.

## 3. Analyse
Show the funnel and where it changed. Separate facts (what the data shows) from likely explanations (releases, campaigns, outages, seasonality). Never claim a cause the data cannot show; say what test would prove it.

## 4. Report
One page in plain words: the headline numbers, what changed, three likely reasons, and two or three recommended actions with the expected effect and how to measure it. Offer a repeatable weekly version. Changes to tracking, dashboards, data exports or who receives the report happen only with the developer's approval.

End with the Mission Control block from the core policy, and append a ledger entry when this service changed files, ran checks or called external services.
