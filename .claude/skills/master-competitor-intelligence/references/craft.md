# Competitor research workflow

1. Infer category, audience, location and success criteria from the developer's brief and the live site/source.
2. Find candidates with WebSearch (several queries: "<category> <city>", "best <category> app",
   "<category> alternative", international equivalents). Pick 3–5 that match audience and offer;
   explain the choice. With no commercial competitor, use analogous tools and say so.
3. Open each primary page with WebFetch and record the URL and access date. Do not log in, submit forms, start trials or contact anyone.
4. Inspect only what is relevant to this project: offering, onboarding, pricing visibility,
   navigation, calls to action, mobile layout, accessibility, trust (reviews, guarantees,
   credentials), support, SEO basics (titles, structured data), AI discoverability.
5. Label every finding: observed_public (seen on the page), vendor_claim (they say so), inference
   (your reasoning). Never infer private dashboards, revenue or conversion rates.
6. Deduplicate against what the project already has (read the code) and against the saved baseline.
7. For each finding record: user benefit, existing coverage, gap, priority, original approach in
   the developer's stack, cost, acceptance test, adopt/defer/reject and reason. Value is an estimate - say so.
8. Adopted findings become plan tasks with task ids, touching named routes/components. Existing-app
   fixes keep design and routes; broader ideas become a separate proposal.
9. After implementation, report each task's outcome with the checks that passed.
Copy ideas, never wording, branding, images, testimonials or code. Never promise rankings.

## Decision-oriented output (gap matrix)
10. Read beyond marketing pages: changelogs, pricing pages, documentation, public reviews and
    support forums. Label each finding observed_public, vendor_claim or inference with URL and date.
11. Produce a feature-gap matrix with columns: competitor capability, evidence, user benefit,
    this project's current position, proposed improvement, priority, acceptance test.
12. Classify every row as **must match**, **differentiate** or **deliberately skip**, with the reason.
13. Re-run a focused pass before major releases, not only for new builds. Save the matrix with its
    date in `.mos/competitors.md` and report what changed since the previous one.
