---
name: mos-localize
description: Make a site or app multilingual: extract text into translation files, add locale routing, translate content with a review step, format dates, numbers and currency per locale, and support right-to-left languages.
argument-hint: "[languages, for example en he]"
---

Before doing any MOS work, run `python3 ".claude/mos/licence.py"`. Continue only on exit 0. On failure, stop this MOS service and explain the licence check; never delete project files or block unrelated tools.


# Localize

Read .claude/mos/policy/core-policy.md first and follow it.

## Assess (read-only)
1. Detect existing internationalisation: the framework's i18n routing (for example Next.js, next-intl, i18next, react-intl, Vue I18n), message files, the `lang` and `dir` attributes, and hard-coded user-facing text. List the languages and regions the developer wants, and who will review translations.
2. Report: strings still hard-coded (with file and line), dates, numbers and prices formatted by hand, images containing text, layout that breaks with longer text or right-to-left direction.

## Implement (only with approval)
3. Use the project's existing library, or propose the standard one for its framework. Locale-aware URLs (for example `/he/...`) are a routing change: an approval checkpoint, with redirects for any URL that moves.
4. Move text into message files with stable keys; never change the meaning of the source text. Use `Intl` (or the library) for dates, numbers, currency and plurals.
5. Right-to-left (Hebrew, Arabic): set `dir="rtl"` per locale, use logical CSS properties (`margin-inline-start`, not `margin-left`), mirror directional icons only, and check at 375px and desktop.
6. Translations: produce a first draft only when asked, marked as machine-drafted and needing native review. Legal, medical, financial and pricing text needs a qualified human reviewer before publishing (public copy is an approval checkpoint). Never invent locally specific facts (addresses, phone numbers, regulations).
7. Add `hreflang`, a language switcher and per-locale metadata, then run `hreflang-check` and `visual-check` on each locale. Report untranslated keys and what a native speaker has not yet reviewed.

End with the Mission Control block from the core policy, and append a ledger entry when this service changed files, ran checks or called external services.
