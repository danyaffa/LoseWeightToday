---
name: mos-site-copy
description: Write or rewrite the words on a website or app page (home, landing, pricing, feature, sign-up) so a visitor quickly understands what it is, who it is for and what to do next. Draft first from real facts only; any file change only after approval.
argument-hint: "[page or file] [draft | review | rewrite]"
---

Before doing any MOS work, run `python3 ".claude/mos/licence.py"`. Continue only on exit 0. On failure, stop this MOS service and explain the licence check; never delete project files or block unrelated tools.


# Site Copy

Read .claude/mos/policy/core-policy.md first and follow it.

Goal: plain, specific words that help the right visitor decide in a few seconds. A visitor should be able to answer three questions from the top of the page alone: what is this, is it for me, and what do I do now. Clear beats clever. Honest beats impressive.

Three modes. Ask which one if the developer did not say:
- **review**: read the current copy and report problems. Nothing is changed. This is the default.
- **draft**: write new copy for a page that has little or none, shown in the reply only.
- **rewrite**: replace existing copy in the project files, only after approval.

## 1. Gather the facts (read-only)
1. Find the page the developer named. If none was named, ask; never pick the whole site on your own.
2. Read the page, the README, any product notes, pricing data and existing brand or tone notes. Say what you found.
3. Ask the developer for the facts you cannot know, in one short list:
   - who the main visitor is, in their own words (for example "owners of small dog-grooming shops");
   - the problem they arrive with and what they use today instead;
   - the one action this page should lead to (sign up, book, buy, contact, download);
   - real proof you may use: customer names with permission, real numbers, reviews, awards.
4. Never invent testimonials, customer names, logos, statistics, prices, guarantees or features. Where proof is missing, write a clearly marked placeholder such as `[REAL CUSTOMER QUOTE NEEDED]`.

## 2. Find the message
Write these down before any page copy, and confirm them with the developer:
- **One-line value:** what the visitor gets, in their words, not the product's internal terms. Example: "Book a court in under a minute" rather than "A next-generation reservation platform".
- **For whom:** the visitor named plainly, so the wrong visitor can tell it is not for them.
- **Why this one:** one or two concrete differences from the usual alternative, each backed by a fact.
- **Main action:** one verb-led button label that says what happens ("Start free trial", "See available times"), not "Submit" or "Learn more".
- **Main worry:** the most likely reason to hesitate (price, effort, trust, switching) and the fact that answers it.

## 3. Shape the page
Suggest an order that fits this page, usually:
1. Headline with the one-line value, and a short supporting line saying for whom and how.
2. The main action, visible on a phone without scrolling.
3. What it does, as two to five concrete outcomes, not a feature dump.
4. How it works in three plain steps, if the process is not obvious.
5. Proof: real quotes, numbers or examples, each with a source.
6. Answers to the main worries: price, setup time, cancelling, data and privacy.
7. A closing repeat of the main action.

Pricing pages also need: what each plan includes in plain words, who each plan is for, what happens at the end of a trial, and how to cancel. Never change a price or plan detail; flag mismatches with the code or payment provider instead.

## 4. Write in plain language
- Short sentences. One idea per sentence. Everyday words a new visitor knows.
- Use "you" for the visitor. Lead with the outcome, then the feature that delivers it.
- Replace vague words (seamless, powerful, robust, cutting-edge, all-in-one, unlock, revolutionise) with a concrete fact, or delete them.
- Prefer numbers and examples a visitor can picture, but only true ones.
- Keep headings scannable: someone reading only the headings should still get the message.
- Match the existing tone notes if there are any; otherwise keep a friendly, direct tone.
- Write accessible copy: link text that makes sense alone (not "click here"), alt text for meaningful images, no meaning carried by colour alone.
- Keep legal text, prices, product claims and policy wording exactly as they are unless the developer asks; send legal wording to `legal-pages`.

## 5. Report or draft
Give, in the reply:
1. The message from step 2.
2. In **review** mode: each problem, most important first, with where it is (file and line or page area), why it costs visitors, and a suggested replacement.
3. In **draft** or **rewrite** mode: the full proposed copy, section by section, with two or three headline options and the reasoning for the one you recommend.
4. A list of every placeholder that needs a real fact from the developer.

In **review** and **draft** mode, stop here and offer a rewrite.

## 6. Change the files (only after approval)
1. Show the list of files you plan to change and wait for the developer's approval. Never change files before that.
2. Change text only. Keep every link target, form field, button handler, tracking attribute, translation key and layout class exactly as it is.
3. If the site is translated, change the source language only and tell the developer which other languages now need updating; offer `localize`.
4. Update the page title and meta description to match the new message, keeping them within normal length (about 60 and 155 characters). For deeper search work, hand over to `seo-audit`.

## 7. Prove nothing broke
1. Confirm every link, field and button from before is still present.
2. Run the project's own checks if they exist (for example lint, typecheck, test and build from `package.json`). Never invent commands the project does not have.
3. If a dev server is available, view the page at phone and desktop widths and check that new text fits without overflowing. Otherwise mark it "checked in code only".
4. Suggest measuring the change with `conversion-review` or `analytics-check` instead of guessing.

Publishing the new copy follows the normal MOS release steps: `verify-deploy` or `release-manager`, each needing the developer's approval to deploy.

End with the communication footer: the end-of-task report and the Mission Control block from the core policy, and append a ledger entry when files changed.
