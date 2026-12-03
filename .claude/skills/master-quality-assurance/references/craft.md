# Master Testing and Quality Assurance workflow

Build an inventory of the relevant pages, controls, roles, data paths, dependencies and external services. For each acceptance criterion, record a concrete check, environment, expected result, actual result and evidence. Use PASS, FAIL, BLOCKED and NOT RUN; do not infer success from absent errors.

Test user-visible behavior and isolate browser state. Use meaningful locators and existing browser tooling. Exercise public and authenticated navigation, registration/sign-in/reset, dashboards, owner/admin isolation, forms, links, APIs and saved data as relevant. Include invalid inputs, forbidden access, duplicate submission, expiry, empty/loading states, network failure and missing configuration.

Run the repository's appropriate lint, type, build and test commands with its lockfile/package manager. Do not add tests that merely restate implementation. Review console/network errors and affected imports. For responsive work inspect actual rendered viewports and keyboard behavior. Firebase rules and SMTP require separate real/emulator evidence; browser stubs cannot establish production service behavior.

Report the exact commit, URLs, commands and results. A mocked client transport test proves adapter handling only; it does not prove model quality or provider authentication. If only a build passed, say Build passed only. E2E not verified. Never claim an exhaustive audit when inventory items remain unchecked.

# Public SEO verification update

For affected business pages, verify actual public HTML, metadata, JSON-LD safety and factual consistency, canonical URLs, sitemap contents, robots groups, response headers and public assets. Confirm private and admin data stay protected. Separate local, browser, Vercel, provider crawl, indexing and AI observation evidence. Use the master-business-seo verification reference when selected.
