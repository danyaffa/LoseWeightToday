# Next.js SEO implementation

Read the actual router, installed framework version, current metadata and content helpers, sitemap/robots sources and all referenced imports. Choose documentation compatible with that version. Do not copy Pages Router files into an App Router app or migrate routes to apply this skill.

## Extend existing pages

Use App Router metadata or generateMetadata in the applicable server route where supported. Use the existing next/head approach for a Pages Router application. Preserve the project's title templates and intended canonical domain.

Set meaningful page titles, descriptions, canonical URLs and social preview metadata using real page content and working images. Confirm metadata inheritance and generated output. Prevent accidental production noindex and incorrect preview or foreign-domain canonicals. Preserve intended preview indexing controls. Do not create keyword doorway pages, duplicate competing pages or a hidden crawler-only experience.

Render meaningful public business and service content in accessible HTML and use crawlable internal links. Review mobile layout, image dimensions, alternative text and actual performance. Do not promise a performance score without measuring it.

## Add structured data carefully

Use JSON-LD on the existing relevant public page. Keep it consistent with visible content. Use a shared existing fact source where available. Avoid duplicate contradictory nodes in nested layouts.

Serialize safely: ordinary JSON.stringify alone does not escape HTML-sensitive content for an inline script. Use the project's proven serialization mechanism or the current Next.js documented escaping of the less-than character as a literal Unicode escape. Test attacker-controlled text containing a closing script tag; it must remain inert data. Never render raw user-supplied JSON as trusted HTML.

An isolated /api/ai-profile response is not evidence that crawlers will discover or consume it. Do not add that route by default. If an existing endpoint is authorized for retention, inspect and preserve its contract; apply input/env validation, rate limiting, try/catch, safe errors and contextual logging as applicable. Never expose private data in it.

## Preserve crawl and sitemap behavior

Find the current source of /robots.txt and /sitemap.xml before editing. Keep one canonical implementation per URL; do not create colliding public files and metadata routes. Keep production origin, XML escaping and response types correct.

List only intended public canonical indexable URLs in sitemaps. Omit private account, patient, admin and tenant-specific records, duplicates, redirects and missing pages. Use lastModified only from real content changes. Preserve working multi-sitemap behavior and language mappings.

Check redirect chains, trailing-slash policy, query duplicates, 404/410 behavior and existing route links. Never change app routes or deploy protection as an SEO shortcut.
