# AI search and crawler access

Treat discovery, indexing, AI citation, agent navigation and model training as distinct outcomes. No file or schema guarantees that an AI system will recommend a business.

## Public discoverability

Use accurate visible information, clear headings, semantic navigation and meaningful links on existing public pages. Inspect signed-out responses and rendered HTML to ensure important business information is available without an account.

Review robots directives, meta/X-Robots-Tag headers, canonical tags, CDN/WAF challenges and hosting protection together. A spoofed crawler User-Agent demonstrates only the response to that request; it is not proof a provider crawled the site. Check actual crawler identity against the provider's published verification guidance when using logs.

Do not disable Vercel protection, weaken authentication, expose Firestore records or allow all bots as a side effect of SEO. Private routes require real authorization even when robots excludes them. A robots disallow rule is not a reliable deindexing or privacy mechanism.

## Search and training preferences

OpenAI documents OAI-SearchBot for ChatGPT search and GPTBot for model-training crawling. Their robots choices are independent. Preserve the owner's existing training preference while reviewing search accessibility. ChatGPT-User is user-triggered access and does not determine search inclusion.

Check current primary documentation for other providers before changing their controls. Do not claim the OpenAI rules govern every AI system. Any new crawler-specific group must preserve the intended restrictions for private paths; a more specific group can change which rules apply.

## Optional files and integrations

Google states its AI search features need no special AI text file or special schema. An optional llms.txt can be a public navigation aid when explicitly useful; do not describe it as a required or proven ranking mechanism.

Do not add MCP servers, commerce actions, paid SEO subscriptions, analytics scripts or new APIs solely for discoverability. Agent transactions require separate authorization and implementation. Keep existing accessible buttons and forms usable, and test requested agent interaction independently of search indexing.
