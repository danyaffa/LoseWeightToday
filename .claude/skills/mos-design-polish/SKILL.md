---
name: mos-design-polish
description: Review a page or screen for the generic, template look that AI-built sites often have, and give it a clear visual identity built from what the product actually does. Audit first; any file change only after approval, keeping every link, form and handler working.
argument-hint: "[page, folder or local URL] [audit | polish | restyle]"
---

Before doing any MOS work, run `python3 ".claude/mos/licence.py"`. Continue only on exit 0. On failure, stop this MOS service and explain the licence check; never delete project files or block unrelated tools.


# Design Polish

Read .claude/mos/policy/core-policy.md first and follow it.

Goal: a page that looks chosen on purpose for this product, not assembled from the first defaults a model reaches for. Good design here means the visitor understands what the product is and what to do next within a few seconds, and the page reads, works and loads well for everyone. Taste never outranks accessibility, honesty or working features.

Three modes. Ask which one if the developer did not say:
- **audit**: report only. Nothing is changed. This is the default.
- **polish**: fix the generic habits listed in step 3 and leave the layout as it is.
- **restyle**: also change type, colour, spacing and layout, keeping all content and behaviour.

## 1. Understand the job of the page (read-only)
1. Find the page or screen the developer named. If they named none, ask; never pick the whole site on your own.
2. Write one sentence: who arrives here, and the one thing they came to do (book, buy, sign up, read, log in, contact). Every later choice serves that action.
3. Read what the project already has: framework, CSS approach (plain CSS, Tailwind, CSS modules, a component library), fonts, colour variables, any brand notes or a `design.md` file. Existing brand decisions win over your preferences. Say what you found.
4. Ask once for real material you cannot make up: logo, product screenshots, real customer names, real numbers. Never invent testimonials, client logos, statistics, awards or prices. Leave a clearly marked placeholder instead.

## 2. Look at it for real
If a dev server or URL is available, view the page at phone (375 px), tablet (768 px) and desktop (1280 px) widths. Use the `visual-check` service if it is set up. If you cannot render it, say so and review the code only, and mark the result "not seen in a browser".

## 3. Find the generic habits
Check for each of these and note where it occurs (file and line, or screenshot area):
- **Hero on autopilot:** a vague headline ("Unlock the power of...", "Your all-in-one platform"), a small label above every heading, two buttons that say nearly the same thing, a gradient blob behind it all.
- **Purple-blue gradient everything:** the same violet-to-blue gradient on buttons, text and backgrounds, with no tie to the brand.
- **Card grids for everything:** three or six identical icon cards with one-line claims, used whether or not the content is a list.
- **Emoji and icon noise:** an emoji or icon on every heading or bullet.
- **Same rhythm everywhere:** every section centred, the same padding, the same width, so nothing stands out and the eye has nowhere to go.
- **Type without hierarchy:** one font at a few similar sizes, all-caps with wide letter spacing used as decoration, body text too light or too small to read.
- **Fake proof:** stock "trusted by" logo rows, five-star ratings or counters with no source.
- **Glass, glow and shadow stacking:** blurred panels, glowing borders and heavy shadows on most elements.
- **Filler copy:** words like seamless, effortless, robust, cutting-edge, next-level, with no concrete fact.
- **The action is buried:** the main action is not visible on a phone without scrolling, or the page does not end with it.

## 4. Check the floor (these always come first)
These are failures, not taste. Fix them before any styling work, whatever the mode:
- text contrast at least 4.5:1 (3:1 for large text and controls);
- a visible keyboard focus style on every link, button and field;
- motion respects `prefers-reduced-motion`;
- nothing overflows sideways or overlaps at 375 px;
- every image has useful alt text or is marked decorative;
- tap targets are comfortably large on a phone.

For a deeper accessibility pass, hand over to `a11y` or `accessibility-remediation`.

## 5. Report
Give a short report:
1. The page's job in one sentence.
2. Floor problems, each with where and the fix.
3. Generic habits found, most visible first, each with a concrete replacement idea tied to this product. For example: "Replace the gradient hero with a real screenshot of the booking calendar and the headline 'Book a court in under a minute'."
4. A proposed direction in plain words: one typeface pairing, a small colour set (one main colour, one accent, neutrals) taken from the brand or the product's subject, a spacing scale, and one distinctive idea that only this product could use.

In **audit** mode, stop here and offer polish or restyle.

## 6. Change it (only after approval)
1. Show the list of files you plan to change and wait for the developer's approval. Never change files before that.
2. Before editing, record what must survive: every link and its target, every form and its fields, every button handler, every heading, and every piece of real content. Keep this list in the reply.
3. Work in small steps. Start with the floor fixes, then the top of the page, check it in the browser, then continue down the page.
4. Reuse the project's existing stack: Tailwind classes in a Tailwind project, CSS variables where variables exist. Do not add a new UI library, font service or build tool without asking.
5. Use only fonts and images the project already has or that the developer approves. Credit any image that needs credit.
6. Keep copy changes separate and clearly listed. Rewrite filler copy only when the developer agrees; never change prices, legal text or product claims.

## 7. Prove nothing broke
1. Compare against the list from step 6.2: every link, field, handler, heading and real content item is still present and working. Report any difference.
2. Run the project's own checks if they exist (for example lint, typecheck, test and build from `package.json`). Never invent commands the project does not have.
3. View the page again at 375, 768 and 1280 px and re-check the floor from step 4.
4. Mark each result as checked in a browser, checked in code only, or not checked.

Publishing the new design follows the normal MOS release steps: `verify-deploy` or `release-manager`, each needing the developer's approval to deploy.

End with the communication footer: the end-of-task report and the Mission Control block from the core policy, and append a ledger entry when files changed.
