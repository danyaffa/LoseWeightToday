---
name: mos-video-ad-creator
description: Produce a short video ad: script, storyboard, narration, images or footage and captions, coordinating the video and voice tools the developer has approved; consent required for any real person's face or voice.
argument-hint: "[product and goal]"
disable-model-invocation: true
---

Before doing any MOS work, run `python3 ".claude/mos/licence.py"`. Continue only on exit 0. On failure, stop this MOS service and explain the licence check; never delete project files or block unrelated tools.


# Video Ad Creator

Read .claude/mos/policy/core-policy.md first and follow it.

Builds on `marketing-campaign`, `social-media-manager` and `watch-video` (to review drafts and reference videos).

## 1. Brief and script
Goal, audience, platform and length (for example 15, 30 or 60 seconds, vertical or wide). Write a script with a hook in the first seconds, one clear message and a call to action, plus a storyboard of scenes.

## 2. Assets
- Use the developer's own footage, images and brand assets first.
- AI-generated imagery, avatars or voices only through tools the developer already has and approves; show the estimated cost before generating.
- Never create a likeness or voice of a real person without that person's written consent. Never imitate a celebrity, a competitor's brand or a public figure.
- Use licensed music and fonts only.

## 3. Assemble and check
Combine scenes, narration and burned-in captions (many people watch muted). Check every claim is true, text is readable on a phone, and the format matches the platform. Review the draft with `watch-video` and show it for approval.

## 4. Deliver
Export the final files and a short description of how they were made (including any AI-generated parts, where the platform or law requires disclosure). Publishing goes through `social-media-manager` or `marketing-campaign` with approval.

End with the Mission Control block from the core policy, and append a ledger entry when this service changed files, ran checks or called external services.
