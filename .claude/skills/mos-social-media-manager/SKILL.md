---
name: mos-social-media-manager
description: Draft, schedule and review social posts for the developer's own authorised accounts: a content calendar, platform-sized posts and images, and results; nothing is posted without approval.
argument-hint: "[accounts and topic]"
disable-model-invocation: true
---

Before doing any MOS work, run `python3 ".claude/mos/licence.py"`. Continue only on exit 0. On failure, stop this MOS service and explain the licence check; never delete project files or block unrelated tools.


# Social Media Manager

Read .claude/mos/policy/core-policy.md first and follow it.

Builds on `content-plan`, `social-preview` and `watch-video`. Uses only accounts the developer owns and has connected.

## 1. Calendar
From the business goals and `content-plan`, draft a two- to four-week calendar: platform, date, topic, format (text, image, short video) and call to action.

## 2. Draft posts
Write each post in the brand's voice, sized for its platform, with alt text for images and correct links (with UTM tags). Claims must be true; no fake engagement, bought followers, impersonation or misleading health or money claims. Respect each platform's rules.

## 3. Approve and schedule
Show every post for approval. Schedule or publish only the approved ones, only through the developer's own connected scheduler or account; if none is connected, deliver a ready-to-paste file instead.

## 4. Review results
With connected account data: reach, engagement, clicks and conversions per post. Recommend what to repeat or drop. Replies to comments and messages are drafted for approval, never sent automatically.

End with the Mission Control block from the core policy, and append a ledger entry when this service changed files, ran checks or called external services.
