#!/usr/bin/env python3
"""MOS site audit engine: read-only, evidence-based website checks scored by a published, versioned rubric.

Standard library only. Sends only GET/HEAD requests to the named site, refuses private-network targets and
redirects (SSRF protection), respects robots.txt when crawling, paces and caps requests, writes no files and
prints one JSON report. Run it only on sites the user owns or is authorised to audit.

Usage:  python3 siteaudit.py <check> <url-or-domain> [options]
Checks: page seo geo schema local keywords links headers privacy email speed a11y pwa conversion indexing
        hreflang content-trust forms analytics social launch rubric
Options: --max-pages N (1-200)  --probe-exposed (headers, own site only)  --dkim-selector S (email)
         --expanded (launch: also run specialist checks)  --allow-private (local dev servers, user's request only)
Optional: PAGESPEED_API_KEY (free Google key) for PageSpeed lab and real-user field data in `speed`.

Scoring (rubric 2026.11): each check has weighted rubric items. Score = 100 x passed weight / verified weight.
Coverage = verified weight / applicable weight. NOT VERIFIED items never count as passes.
"""
from __future__ import annotations

import argparse
from collections import Counter, deque
import html
from html.parser import HTMLParser
import ipaddress
import json
import os
from pathlib import Path
import re
import shutil
import socket
import ssl
import struct
import subprocess
import sys
import time
from urllib.error import HTTPError, URLError
from urllib.parse import quote, urldefrag, urljoin, urlparse
from urllib.request import HTTPRedirectHandler, Request, build_opener
from urllib import robotparser

VERSION = "2.0.0"
RUBRIC_VERSION = "2026.11"
UA = "MOS-SiteAudit/2.0 (+https://www.masterofallskills.com; read-only website check)"
MAX_BYTES = 3_000_000
TIMEOUT = 20
CRAWL_DELAY = 0.25                       # seconds between crawl requests to the same site
ALLOW_PRIVATE = False                    # set by --allow-private (the user's own local dev server only)
HERE = Path(__file__).resolve().parent
AI_SEARCH = ["OAI-SearchBot", "ChatGPT-User", "Claude-SearchBot", "Claude-User", "PerplexityBot"]
AI_TRAINING = ["GPTBot", "ClaudeBot", "Google-Extended", "Applebot-Extended", "CCBot"]
TRACKERS = {"google-analytics.com": "Google Analytics", "googletagmanager.com": "Google Tag Manager",
            "connect.facebook.net": "Meta Pixel", "hotjar.com": "Hotjar", "clarity.ms": "Microsoft Clarity",
            "analytics.tiktok.com": "TikTok Pixel", "snap.licdn.com": "LinkedIn Insight", "doubleclick.net": "Google Ads",
            "static.ads-twitter.com": "X/Twitter Pixel", "cdn.segment.com": "Segment", "js.hs-scripts.com": "HubSpot",
            "mixpanel.com": "Mixpanel", "fullstory.com": "FullStory", "plausible.io": "Plausible",
            "va.vercel-scripts.com": "Vercel Analytics", "/_vercel/insights": "Vercel Analytics"}
CONSENT_TOOLS = {"cookiebot": "Cookiebot", "onetrust": "OneTrust", "cookieyes": "CookieYes", "termly": "Termly",
                 "iubenda": "iubenda", "osano": "Osano", "usercentrics": "Usercentrics", "klaro": "Klaro",
                 "cookieconsent": "Cookie Consent", "consentmanager": "consentmanager"}
STOP = set("a an and are as at be but by for from has have how i if in into is it its of on or our so that the their "
           "them then there these they this to up us was we what when where which who why will with you your all can "
           "more get new now one only out see use about also any not no do does just make than very".split())
REQUIRED_SCHEMA = {"Organization": ["name", "url"], "LocalBusiness": ["name", "address", "telephone"],
                   "Product": ["name", "offers"], "Offer": ["price", "priceCurrency"], "Article": ["headline", "datePublished"],
                   "BlogPosting": ["headline", "datePublished"], "FAQPage": ["mainEntity"], "BreadcrumbList": ["itemListElement"],
                   "WebSite": ["name", "url"], "SoftwareApplication": ["name", "offers"], "Event": ["name", "startDate", "location"],
                   "Review": ["reviewRating", "author"], "Recipe": ["name", "recipeIngredient"]}
CTA_WORDS = re.compile(r"\b(buy|get started|start|sign up|register|book|order|subscribe|contact|call|try|join|download|quote|demo|shop|enquire|inquire)\b", re.I)
RTL_LANGS = ("he", "iw", "ar", "fa", "ur", "yi", "ps", "dv")
HEALTH = re.compile(r"\b(diagnos\w*|treatment|symptom\w*|medication|dosage|disease|therapy|clinical|patient\w*|cure[sd]?|supplement\w*|longevity|health)\b", re.I)
CLAIMS = re.compile(r"\b(guaranteed?|cures?|miracle|100% (safe|effective|natural)|no side effects|clinically proven|scientifically proven|"
                    r"best in the world|number one|instantly|permanent(ly)? (fix|cure)|risk[- ]free)\b", re.I)


# ---------------------------------------------------------------- rubric (published and versioned)
# check -> {item: (weight, finding-id prefixes, launch blocker?)}
RUBRIC = {
    "seo": {"reachable": (10, ("unreachable", "status"), True), "https": (8, ("https",), True), "indexable": (10, ("noindex",), False),
            "canonical_valid": (8, ("canonical-offsite",), False), "canonical_present": (2, ("canonical-missing",), False),
            "title_present": (8, ("title-missing",), False), "title_length": (2, ("title-length",), False),
            "titles_unique": (5, ("duplicate-titles",), False), "description_present": (5, ("description-missing",), False),
            "description_length": (2, ("description-length",), False), "descriptions_unique": (2, ("duplicate-descriptions",), False),
            "single_h1": (5, ("h1-count",), False), "html_lang": (2, ("lang-missing",), False), "mobile_viewport": (6, ("viewport-missing",), False),
            "image_alt": (4, ("img-alt",), False), "content_depth": (3, ("thin-content",), False), "open_graph": (2, ("open-graph",), False),
            "direct_links": (2, ("redirect-chain",), False), "robots_txt": (2, ("robots-missing",), False), "sitemap": (5, ("sitemap-missing",), False)},
    "geo": {"reachable": (10, ("unreachable",), True), "ai_search_access": (15, ("ai-search-blocked",), False),
            "search_engine_access": (15, ("search-blocked",), True), "structured_data_valid": (10, ("jsonld-invalid",), False),
            "entity_data": (10, ("entity-schema",), False), "entity_profiles": (4, ("sameas",), False),
            "server_rendered_text": (15, ("js-only-content",), False), "answer_format": (8, ("answer-format",), False),
            "about_page": (5, ("about-page",), False), "freshness": (4, ("freshness",), False)},
    "schema": {"reachable": (10, ("unreachable",), True), "schema_present": (10, ("no-schema",), False), "schema_parses": (10, ("jsonld-invalid",), False),
               "required_properties": (8, ("schema-missing-props",), False), "schema_context": (4, ("schema-context",), False),
               "breadcrumbs": (2, ("breadcrumbs",), False)},
    "local": {"localbusiness_schema": (10, ("localbusiness-schema",), False), "localbusiness_complete": (6, ("localbusiness-props",), False),
              "nap_consistent": (8, ("nap-phone",), False), "phone_present": (6, ("phone-missing",), False),
              "map_link": (3, ("map-link",), False), "contact_page": (6, ("contact-page",), False),
              "business_profile": (8, ("business-profile",), False)},
    "keywords": {"distinct_topics": (5, ("cannibalisation",), False), "topic_in_body": (3, ("focus-not-in-body",), False),
                 "search_demand": (5, ("search-demand",), False)},
    "links": {"internal_links": (10, ("broken-internal",), False), "external_links": (3, ("broken-external",), False),
              "redirect_chains": (3, ("redirect-chain",), False), "https_links": (4, ("http-links",), False)},
    "headers": {"reachable": (10, ("unreachable",), True), "https": (10, ("https",), True), "http_redirect": (8, ("http-redirect",), False),
                "hsts": (8, ("strict-transport-security",), False), "csp": (6, ("content-security-policy",), False),
                "nosniff": (3, ("x-content-type-options",), False), "referrer_policy": (2, ("referrer-policy",), False),
                "permissions_policy": (2, ("permissions-policy",), False), "clickjacking": (5, ("clickjacking",), False),
                "csp_inline": (2, ("csp-unsafe-inline",), False), "version_leak": (2, ("version-leak",), False),
                "cookie_flags": (5, ("cookie-flags",), False), "mixed_content": (8, ("mixed-content",), False),
                "certificate": (6, ("tls-expiry",), False), "exposed_files": (10, ("exposed-file",), True)},
    "privacy": {"reachable": (10, ("unreachable",), True), "tracker_consent": (10, ("trackers-without-consent",), False),
                "privacy_policy": (10, ("privacy-policy",), False), "terms": (3, ("terms",), False),
                "first_load_cookies": (5, ("cookies-before-consent",), False), "form_notice": (5, ("form-notice",), False)},
    "email": {"mx": (3, ("mx",), False), "spf_present": (10, ("spf-missing",), False), "spf_single": (6, ("spf-multiple",), False),
              "spf_strict": (6, ("spf-open",), False), "spf_lookups": (3, ("spf-lookups",), False), "dmarc_present": (10, ("dmarc-missing",), False),
              "dmarc_enforced": (5, ("dmarc-none",), False), "dkim": (8, ("dkim-missing",), False)},
    "speed": {"reachable": (10, ("unreachable",), True), "lab_performance": (30, ("lighthouse-", "lab-"), False),
              "field_core_web_vitals": (15, ("field-",), False), "performance_opportunities": (5, ("psi-",), False),
              "server_response": (15, ("ttfb",), False), "page_weight": (15, ("page-weight", "large-assets"), False),
              "compression": (5, ("compression",), False), "render_blocking": (5, ("blocking-scripts",), False),
              "image_dimensions": (5, ("img-dimensions",), False)},
    "a11y": {"reachable": (10, ("unreachable",), True), "html_lang": (4, ("html-lang",), False), "image_alt": (8, ("img-alt",), False),
             "form_labels": (8, ("form-labels",), False), "link_names": (5, ("link-name",), False), "button_names": (5, ("button-name",), False),
             "heading_order": (3, ("heading-order",), False), "zoom_allowed": (8, ("zoom-disabled",), False), "tabindex": (2, ("tabindex",), False),
             "iframe_titles": (3, ("iframe-title",), False), "no_autoplay": (4, ("autoplay",), False), "skip_link": (2, ("skip-link",), False),
             "automated_wcag_scan": (15, ("axe-",), False), "keyboard_and_screen_reader": (5, ("manual-",), False)},
    "pwa": {"reachable": (10, ("unreachable",), True), "https": (8, ("https",), False), "manifest": (10, ("manifest-missing",), False),
            "manifest_valid": (8, ("manifest-invalid",), False),
            "manifest_fields": (6, ("manifest-name", "manifest-short_name", "manifest-start_url", "manifest-display", "manifest-icons"), False),
            "icons": (8, ("icon-",), False), "maskable_icon": (2, ("maskable",), False), "apple_touch_icon": (4, ("apple-touch-icon",), False),
            "theme_color": (2, ("theme-color",), False), "service_worker": (4, ("service-worker",), False)},
    "conversion": {"reachable": (10, ("unreachable",), True), "cta_present": (10, ("no-cta",), False), "cta_early": (6, ("cta-late",), False),
                   "cta_focus": (3, ("too-many-ctas",), False), "value_proposition": (6, ("value-prop",), False), "form_length": (5, ("long-form",), False),
                   "social_proof": (6, ("social-proof",), False), "risk_reversal": (3, ("risk-reversal",), False),
                   "contact": (6, ("contact",), False), "pricing": (3, ("pricing",), False)},
    "indexing": {"reachable": (10, ("unreachable", "status"), True), "robots_allows": (10, ("robots-blocks",), True),
                 "indexable": (10, ("noindex",), False), "canonical_consistent": (8, ("canonical-conflict",), False),
                 "direct": (4, ("redirect-chain",), False), "sitemap_present": (5, ("sitemap-missing",), False),
                 "sitemap_urls_clean": (6, ("sitemap-bad-url",), False), "sitemap_coverage": (4, ("sitemap-coverage",), False),
                 "google_index_status": (10, ("search-console",), False)},
    "hreflang": {"html_lang": (4, ("lang-missing",), False), "valid_codes": (6, ("hreflang-code",), False),
                 "reciprocal": (8, ("hreflang-return",), False), "self_reference": (4, ("hreflang-self",), False),
                 "x_default": (2, ("hreflang-x-default",), False), "canonical_alignment": (6, ("hreflang-canonical",), False),
                 "rtl_direction": (6, ("rtl-dir",), False), "lang_matches": (4, ("lang-mismatch",), False)},
    "content-trust": {"reachable": (10, ("unreachable",), True), "author": (8, ("author",), False), "dates": (6, ("dates",), False),
                      "sources": (6, ("sources",), False), "about_contact": (5, ("about-contact",), False), "claims": (8, ("claims",), False),
                      "expert_review": (8, ("health-review",), False)},
    "forms": {"reachable": (10, ("unreachable",), True), "labels": (8, ("form-labels",), False), "required_marked": (3, ("required-marking",), False),
              "input_types": (4, ("input-types",), False), "autocomplete": (3, ("autocomplete",), False),
              "secure_action": (8, ("insecure-action",), True), "spam_protection": (3, ("spam-protection",), False),
              "error_recovery": (6, ("error-recovery",), False), "success_state": (6, ("success-state",), False)},
    "analytics": {"reachable": (10, ("unreachable",), True), "no_duplicates": (6, ("duplicate-tag",), False),
                  "consent_handling": (6, ("analytics-consent",), False), "conversion_events": (8, ("conversion-events",), False),
                  "analytics_present": (3, ("no-analytics",), False)},
    "social": {"reachable": (10, ("unreachable",), True), "og_title": (5, ("og-title",), False), "og_description": (4, ("og-description",), False),
               "og_image": (8, ("og-image",), False), "og_image_reachable": (6, ("og-image-unreachable",), False),
               "og_image_size": (5, ("og-image-size",), False), "og_url": (2, ("og-url",), False), "twitter_card": (3, ("twitter-card",), False),
               "share_title_length": (2, ("share-title-length",), False)},
}
LAUNCH_WEIGHTS = {"seo": 30, "geo": 15, "speed": 20, "a11y": 20, "headers": 15}


# ---------------------------------------------------------------- network safety (SSRF) and fetching
class Blocked(Exception):
    pass


def host_allowed(host):
    """Refuse loopback, private, link-local, reserved and metadata addresses unless --allow-private."""
    if ALLOW_PRIVATE:
        return True
    host = (host or "").strip("[]").lower()
    if not host or host == "localhost" or host.endswith((".localhost", ".local", ".internal", ".lan", ".home.arpa")):
        return False
    try:
        addresses = [ipaddress.ip_address(host)]
    except ValueError:
        try:
            addresses = [ipaddress.ip_address(a[4][0].split("%")[0]) for a in socket.getaddrinfo(host, None)]
        except OSError:
            # Name does not resolve here. Behind an HTTPS proxy the proxy resolves it (and cannot reach this
            # machine's private network); without a proxy the request would fail anyway.
            return bool(os.environ.get("HTTPS_PROXY") or os.environ.get("https_proxy"))
    return bool(addresses) and all(a.is_global and not a.is_multicast for a in addresses)


def check_target(url):
    parts = urlparse(url)
    if parts.scheme not in ("http", "https") or not parts.hostname:
        raise Blocked("only http(s) URLs can be audited")
    if parts.username or parts.password:
        raise Blocked("URLs with embedded credentials are refused")
    if not host_allowed(parts.hostname):
        raise Blocked("private or internal network address refused: %s (use --allow-private only for your own local dev server)" % parts.hostname)


class _Chain(HTTPRedirectHandler):
    def __init__(self):
        self.hops = []

    def redirect_request(self, req, fp, code, msg, headers, newurl):
        check_target(urljoin(req.full_url, newurl))        # every redirect hop is re-validated
        self.hops.append({"status": code, "to": newurl})
        if len(self.hops) > 10:
            return None
        return super().redirect_request(req, fp, code, msg, headers, newurl)


def fetch(url, method="GET", limit=MAX_BYTES, accept_encoding=False):
    """One request; never raises. Returns status, final URL, redirect hops, headers, body text and timings."""
    chain = _Chain()
    opener = build_opener(chain)
    started = time.time()
    out = {"url": url, "method": method, "status": None, "final_url": url, "redirects": chain.hops,
           "headers": {}, "set_cookies": [], "body": "", "bytes": 0, "ms": None, "ttfb_ms": None, "error": None}
    try:
        check_target(url)
        headers = {"User-Agent": UA, "Accept": "text/html,application/xhtml+xml,*/*;q=0.8", "Accept-Language": "en"}
        if accept_encoding:
            headers["Accept-Encoding"] = "gzip, deflate, br"
        with opener.open(Request(url, method=method, headers=headers), timeout=TIMEOUT) as resp:
            out["ttfb_ms"] = round((time.time() - started) * 1000)
            out["status"], out["final_url"] = resp.status, resp.geturl()
            out["headers"] = {k.lower(): v for k, v in resp.headers.items()}
            out["set_cookies"] = resp.headers.get_all("Set-Cookie") or []
            if method == "GET" and not accept_encoding:
                raw = resp.read(limit + 1)
                out["truncated"] = len(raw) > limit
                raw = raw[:limit]
                out["bytes"] = len(raw)
                out["raw"] = raw[:65536]
                out["body"] = raw.decode(resp.headers.get_content_charset() or "utf-8", errors="replace")
    except Blocked as err:
        out["error"] = "Blocked: " + str(err)
    except HTTPError as err:
        out["status"], out["final_url"] = err.code, err.geturl() or url
        out["headers"] = {k.lower(): v for k, v in (err.headers or {}).items()}
    except (URLError, OSError, ValueError, ssl.SSLError) as err:
        reason = getattr(err, "reason", err)
        out["error"] = ("Blocked: " + str(reason)) if isinstance(reason, Blocked) else type(err).__name__ + ": " + str(reason)[:200]
    out["ms"] = round((time.time() - started) * 1000)
    return out


def normalise(url):
    url = url.strip()
    if not re.match(r"^https?://", url, re.I):
        url = "https://" + url
    if not urlparse(url).hostname:
        raise SystemExit(json.dumps({"error": "invalid URL"}))
    return urldefrag(url)[0]


def same_site(a, b):
    return (urlparse(a).hostname or "").removeprefix("www.") == (urlparse(b).hostname or "").removeprefix("www.")


# ---------------------------------------------------------------- HTML parsing
class Page(HTMLParser):
    def __init__(self, base):
        super().__init__(convert_charrefs=True)
        self.base = base
        self.title, self.lang, self.dir, self.meta, self.links, self.headings = "", None, None, {}, [], []
        self.canonical, self.hreflang, self.images, self.scripts, self.styles = None, [], [], [], []
        self.jsonld, self.forms, self.inputs, self.labels, self.buttons, self.iframes = [], [], [], set(), [], []
        self.icons, self.manifest, self.text = [], None, []
        self.tabindex_positive, self.autoplay, self.viewport, self.honeypot = 0, 0, None, False
        self._stack, self._buf, self._in = [], [], None

    def handle_starttag(self, tag, attrs):
        a = {k.lower(): (v or "") for k, v in attrs}
        if a.get("tabindex", "").lstrip("-").isdigit() and int(a["tabindex"]) > 0:
            self.tabindex_positive += 1
        if tag == "html":
            self.lang, self.dir = a.get("lang") or None, a.get("dir") or None
        elif tag == "title":
            self._in = "title"
        elif tag == "meta":
            key = (a.get("name") or a.get("property") or a.get("http-equiv") or "").lower()
            if key:
                self.meta[key] = a.get("content", "")
            if key == "viewport":
                self.viewport = a.get("content", "")
        elif tag == "link":
            rel = a.get("rel", "").lower()
            href = urljoin(self.base, a.get("href", "")) if a.get("href") else ""
            if "canonical" in rel.split():
                self.canonical = href
            if "alternate" in rel and a.get("hreflang"):
                self.hreflang.append({"lang": a["hreflang"], "href": href})
            if "stylesheet" in rel:
                self.styles.append(href)
            if "icon" in rel or "apple-touch-icon" in rel:
                self.icons.append({"rel": rel, "href": href, "sizes": a.get("sizes", "")})
            if "manifest" in rel:
                self.manifest = href
        elif tag == "a":
            self.links.append({"href": urljoin(self.base, a.get("href", "")), "raw": a.get("href", ""),
                               "rel": a.get("rel", ""), "text": "", "aria": a.get("aria-label", "") or a.get("title", "")})
            self._stack.append(("a", len(self.links) - 1))
        elif tag in ("h1", "h2", "h3", "h4", "h5", "h6"):
            self.headings.append({"level": int(tag[1]), "text": ""})
            self._stack.append(("h", len(self.headings) - 1))
        elif tag == "img":
            self.images.append({"src": urljoin(self.base, a.get("src", "")), "alt": a.get("alt"),
                                "width": a.get("width"), "height": a.get("height"), "loading": a.get("loading")})
        elif tag == "script":
            if a.get("type", "").lower() == "application/ld+json":
                self._in, self._buf = "jsonld", []
            else:
                self._in = "script"
                if a.get("src"):
                    self.scripts.append({"src": urljoin(self.base, a["src"]), "async": "async" in a or "defer" in a})
        elif tag == "style":
            self._in = "style"
        elif tag == "form":
            action = a.get("action", "")
            self.forms.append({"action": urljoin(self.base, action) if action else self.base, "method": a.get("method", "get").lower(), "fields": 0})
        elif tag in ("input", "select", "textarea"):
            kind = a.get("type", "text").lower() if tag == "input" else tag
            if kind not in ("hidden", "submit", "button", "image", "reset"):
                self.inputs.append({"id": a.get("id"), "aria": a.get("aria-label") or a.get("aria-labelledby") or a.get("title"),
                                    "type": kind, "name": a.get("name") or "", "required": "required" in a or a.get("aria-required") == "true",
                                    "autocomplete": a.get("autocomplete"), "placeholder": a.get("placeholder", "")})
                if self.forms:
                    self.forms[-1]["fields"] += 1
            if kind in ("submit", "button"):
                self.buttons.append({"text": a.get("value", ""), "aria": a.get("aria-label", "")})
            if re.search(r"honeypot|^hp_|_gotcha|bot-field", a.get("name", ""), re.I):
                self.honeypot = True
        elif tag == "label" and a.get("for"):
            self.labels.add(a["for"])
        elif tag == "button":
            self.buttons.append({"text": "", "aria": a.get("aria-label", "") or a.get("title", "")})
            self._stack.append(("b", len(self.buttons) - 1))
        elif tag == "iframe":
            self.iframes.append({"src": a.get("src", ""), "title": a.get("title", "")})
        elif tag in ("video", "audio") and "autoplay" in a and "muted" not in a:
            self.autoplay += 1

    def handle_endtag(self, tag):
        if tag in ("title", "script", "style"):
            if self._in == "jsonld" and tag == "script":
                self.jsonld.append("".join(self._buf))
            self._in = None
        elif self._stack and ((tag == "a" and self._stack[-1][0] == "a") or (tag.startswith("h") and len(tag) == 2 and self._stack[-1][0] == "h")
                              or (tag == "button" and self._stack[-1][0] == "b")):
            self._stack.pop()

    def handle_data(self, data):
        if self._in == "title":
            self.title += data
        elif self._in == "jsonld":
            self._buf.append(data)
        elif self._in in ("script", "style"):
            return
        else:
            self.text.append(data)
            for kind, index in self._stack:
                if kind == "a":
                    self.links[index]["text"] += data
                elif kind == "h":
                    self.headings[index]["text"] += data
                elif kind == "b":
                    self.buttons[index]["text"] += data


def parse(url, body):
    page = Page(url)
    try:
        page.feed(body)
        page.close()
    except Exception:                                    # malformed HTML: keep what was parsed
        pass
    page.title = " ".join(page.title.split())
    for h in page.headings:
        h["text"] = " ".join(h["text"].split())
    for link in page.links:
        link["text"] = " ".join(link["text"].split())
    page.visible_text = " ".join(" ".join(page.text).split())
    page.is_html = True
    return page


def jsonld_items(page):
    items, errors = [], []
    def walk(node):
        if isinstance(node, list):
            for n in node:
                walk(n)
        elif isinstance(node, dict):
            if "@graph" in node:
                walk(node["@graph"])
            if "@type" in node:
                items.append(node)
            for key, value in node.items():
                if key != "@graph" and isinstance(value, (dict, list)):
                    walk(value)
    for block in page.jsonld:
        try:
            walk(json.loads(block))
        except ValueError as err:
            errors.append(str(err)[:120])
    return items, errors


def types_of(item):
    t = item.get("@type")
    return t if isinstance(t, list) else [t]


# ---------------------------------------------------------------- findings and rubric scoring
def finding(fid, severity, title, evidence, fix, kind="observed"):
    return {"id": fid, "severity": severity, "title": title, "evidence": evidence, "fix": fix, "kind": kind}


def rubric_item(check, fid):
    for item, (_w, prefixes, _b) in RUBRIC.get(check, {}).items():
        if any(fid == p or (p.endswith("-") and fid.startswith(p)) or fid.startswith(p + "-") for p in prefixes):
            return item
    return None


def report(check, target, findings, facts, notes=(), not_verified=(), na=(), meta=None):
    """Rubric scoring: FAIL = an item with a non-info finding; NOT VERIFIED / N/A as declared; otherwise PASS."""
    rubric = RUBRIC.get(check, {})
    unreachable = any(f["id"] == "unreachable" for f in findings)
    failed = {rubric_item(check, f["id"]) for f in findings if f["severity"] != "info"}
    items = {}
    for item, (weight, _p, _blocker) in rubric.items():
        if item in failed:
            status = "FAIL"
        elif unreachable or item in not_verified:
            status = "NOT VERIFIED"
        elif item in na:
            status = "N/A"
        else:
            status = "PASS"
        items[item] = {"status": status, "weight": weight}
    verified = sum(v["weight"] for v in items.values() if v["status"] in ("PASS", "FAIL"))
    applicable = sum(v["weight"] for v in items.values() if v["status"] != "N/A")
    passed = sum(v["weight"] for v in items.values() if v["status"] == "PASS")
    for f in findings:
        item = rubric_item(check, f["id"])
        f["rubric_item"] = item
        f["status"] = "FAIL" if f["severity"] != "info" else "INFO"
        f["launch_blocker"] = bool(item and rubric[item][2] and f["severity"] == "high")
        f.setdefault("retest", "python3 siteaudit.py %s %s" % (check, target))
    ordered = sorted(findings, key=lambda f: (not f["launch_blocker"], ["high", "medium", "low", "info"].index(f["severity"])))
    return {"tool": "mos-siteaudit", "version": VERSION, "rubric_version": RUBRIC_VERSION, "check": check, "target": target,
            "checked_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
            "score": round(100 * passed / verified) if verified else None,
            "coverage": round(100 * verified / applicable) if applicable else None,
            "rubric": items, "blockers": [f["title"] for f in ordered if f["launch_blocker"]],
            "counts": dict(Counter(f["severity"] for f in findings)), "findings": ordered, "facts": facts,
            "meta": dict({"user_agent": UA, "python": sys.version.split()[0], "allow_private": ALLOW_PRIVATE}, **(meta or {})),
            "notes": list(notes) + ["Score = 100 x passed weight / verified weight (rubric %s); coverage = verified / applicable weight. "
                                    "NOT VERIFIED items never count as passes." % RUBRIC_VERSION]}


def unreachable_report(check, url, resp):
    return report(check, url, [finding("unreachable", "high", "Site unreachable or refused", resp.get("error") or "status %s" % resp.get("status"),
                                       "Check the URL, DNS and hosting.")], {})


def get_page(url):
    resp = fetch(url)
    return resp, (None if resp["error"] else parse(resp["final_url"], resp["body"]))


# ---------------------------------------------------------------- page-level SEO
def page_facts(url, resp, page):
    words = len(re.findall(r"\w+", page.visible_text))
    return {"url": resp["final_url"], "status": resp["status"], "ms": resp["ms"], "bytes": resp["bytes"],
            "title": page.title, "title_length": len(page.title), "description": page.meta.get("description", ""),
            "description_length": len(page.meta.get("description", "")), "canonical": page.canonical,
            "robots_meta": page.meta.get("robots", ""), "x_robots": resp["headers"].get("x-robots-tag", ""),
            "h1": [h["text"] for h in page.headings if h["level"] == 1], "lang": page.lang, "viewport": page.viewport,
            "words": words, "images": len(page.images), "images_without_alt": sum(1 for i in page.images if i["alt"] is None),
            "og_title": page.meta.get("og:title", ""), "og_image": page.meta.get("og:image", ""),
            "jsonld_types": sorted({str(t) for i in jsonld_items(page)[0] for t in types_of(i)}), "hreflang": page.hreflang,
            "redirects": resp["redirects"]}


def page_findings(f):
    out, url = [], f["url"]
    if f["status"] != 200:
        out.append(finding("status", "high", "Page does not return 200", "%s returned %s" % (url, f["status"]), "Fix the route or redirect it to a live page."))
        return out
    if not f["title"]:
        out.append(finding("title-missing", "high", "Missing <title>", url, "Add a unique 30-60 character title naming the page topic and brand."))
    elif not 25 <= f["title_length"] <= 65:
        out.append(finding("title-length", "low", "Title length %d characters" % f["title_length"], "%s: %r" % (url, f["title"]), "Aim for 30-60 characters."))
    if not f["description"]:
        out.append(finding("description-missing", "medium", "Missing meta description", url, "Add a 120-160 character description with the main benefit."))
    elif not 70 <= f["description_length"] <= 170:
        out.append(finding("description-length", "low", "Meta description length %d" % f["description_length"], url, "Aim for 120-160 characters."))
    if len(f["h1"]) != 1:
        out.append(finding("h1-count", "medium", "%d <h1> headings" % len(f["h1"]), "%s: %s" % (url, f["h1"][:3]), "Use exactly one H1 that states the page topic."))
    if not f["canonical"]:
        out.append(finding("canonical-missing", "low", "No canonical link", url, "Add <link rel=\"canonical\"> pointing to the preferred URL."))
    elif not same_site(f["canonical"], url):
        out.append(finding("canonical-offsite", "high", "Canonical points to another site", "%s -> %s" % (url, f["canonical"]), "Point the canonical at this site's own URL."))
    if "noindex" in (f["robots_meta"] + f["x_robots"]).lower():
        out.append(finding("noindex", "high", "Page is set to noindex", url, "Remove noindex if this page should appear in search (keep it on private pages such as accounts)."))
    if not f["lang"]:
        out.append(finding("lang-missing", "low", "<html> has no lang attribute", url, "Add lang=\"en\" (or the page language)."))
    if not f["viewport"]:
        out.append(finding("viewport-missing", "high", "No mobile viewport meta tag", url, "Add <meta name=\"viewport\" content=\"width=device-width, initial-scale=1\">."))
    if f["images_without_alt"]:
        out.append(finding("img-alt", "medium", "%d images without alt text" % f["images_without_alt"], url, "Describe meaningful images in alt; alt=\"\" for decorative ones."))
    if f["words"] < 250:
        out.append(finding("thin-content", "low", "Only %d words of visible text" % f["words"], url, "Add useful, specific text that answers what visitors search for.", "inferred"))
    if not f["og_title"] or not f["og_image"]:
        out.append(finding("open-graph", "low", "Open Graph title/image missing", url, "Add og:title, og:description and og:image."))
    if len(f["redirects"]) > 1:
        out.append(finding("redirect-chain", "low", "%d redirects before the page" % len(f["redirects"]), json.dumps(f["redirects"])[:300], "Link directly to the final URL."))
    return out


def check_page(url):
    resp, page = get_page(url)
    if not page:
        return unreachable_report("seo", url, resp)
    facts = page_facts(url, resp, page)
    return report("seo", url, page_findings(facts), facts, not_verified=("titles_unique", "descriptions_unique", "robots_txt", "sitemap"),
                  meta={"pages_sampled": 1})


# ---------------------------------------------------------------- crawling
def robots_for(url):
    root = "{0.scheme}://{0.netloc}".format(urlparse(url))
    resp = fetch(root + "/robots.txt")
    parser = robotparser.RobotFileParser()
    text = resp["body"] if resp["status"] == 200 and "<html" not in resp["body"][:300].lower() else ""
    parser.parse(text.splitlines())
    return parser, text, resp["status"], re.findall(r"(?im)^\s*sitemap:\s*(\S+)", text)


def sitemap_urls(url, declared, limit=500):
    root = "{0.scheme}://{0.netloc}".format(urlparse(url))
    queue, seen, urls, found = deque(declared or [root + "/sitemap.xml"]), set(), [], []
    while queue and len(seen) < 10 and len(urls) < limit:
        sm = queue.popleft()
        if sm in seen:
            continue
        seen.add(sm)
        resp = fetch(sm)
        if resp["status"] != 200 or "<loc>" not in resp["body"]:
            continue
        found.append(sm)
        locs = [html.unescape(x.strip()) for x in re.findall(r"<loc>\s*([^<]+?)\s*</loc>", resp["body"])]
        if "<sitemapindex" in resp["body"]:
            queue.extend(locs)
        else:
            urls.extend(locs)
    return found, urls[:limit]


def crawl(start, max_pages):
    rp, robots_text, robots_status, declared = robots_for(start)
    sitemaps, listed = sitemap_urls(start, declared)
    queue, seen, pages, edges = deque([start] + [u for u in listed if same_site(u, start)]), set(), [], []
    while queue and len(pages) < max_pages:
        url = urldefrag(queue.popleft())[0]
        if url in seen or not same_site(url, start):
            continue
        seen.add(url)
        if robots_text and not rp.can_fetch(UA, url):
            continue
        if pages:
            time.sleep(CRAWL_DELAY)
        resp = fetch(url)
        is_html = "html" in resp["headers"].get("content-type", "")
        page = parse(resp["final_url"], resp["body"] if is_html else "")
        page.is_html = is_html
        pages.append((url, resp, page))
        for link in page.links:
            href = urldefrag(link["href"])[0]
            if href.startswith(("http://", "https://")):
                edges.append((url, href, link))
                if same_site(href, start) and href not in seen and not re.search(r"\.(pdf|jpg|jpeg|png|gif|webp|svg|zip|mp4|mp3)$", href, re.I):
                    queue.append(href)
    return {"robots_status": robots_status, "robots_text": robots_text, "sitemaps": sitemaps, "sitemap_list": listed,
            "pages": pages, "edges": edges, "robots": rp, "max_pages": max_pages}


def crawl_meta(site):
    return {"pages_sampled": len(site["pages"]), "crawl_limit": site["max_pages"], "crawl_delay_s": CRAWL_DELAY,
            "robots_respected": True, "sampled_urls": [u for u, _r, _p in site["pages"]][:50]}


def crawl_failed(site):
    return not site["pages"] or site["pages"][0][1]["error"]


def crawl_unreachable(check, url, site):
    resp = site["pages"][0][1] if site["pages"] else {"error": "robots.txt blocks the start page", "status": None}
    return unreachable_report(check, url, resp)


def merge_repeats(findings):
    """One finding per issue type, listing affected pages, so a sitewide template issue is not counted 20 times."""
    grouped = {}
    for f in findings:
        if f["id"] in grouped:
            grouped[f["id"]]["pages"] += 1
            if len(grouped[f["id"]]["evidence"]) < 400:
                grouped[f["id"]]["evidence"] += " | " + f["evidence"][:120]
        else:
            grouped[f["id"]] = dict(f, pages=1)
    for g in grouped.values():
        if g["pages"] > 1:
            g["title"] += " (%d pages)" % g["pages"]
    return list(grouped.values())


def check_seo(url, max_pages):
    site = crawl(url, max_pages)
    if crawl_failed(site):
        return crawl_unreachable("seo", url, site)
    findings, facts = [], {"robots_txt": site["robots_status"], "sitemaps": site["sitemaps"], "sitemap_urls": len(site["sitemap_list"]), "pages": []}
    home = site["pages"][0][1]
    if not home["final_url"].startswith("https://"):
        findings.append(finding("https", "high", "Site is not served over HTTPS", home["final_url"], "Serve every page over HTTPS and redirect HTTP to HTTPS."))
    if site["robots_status"] != 200:
        findings.append(finding("robots-missing", "low", "No robots.txt", "status %s" % site["robots_status"], "Add /robots.txt with a Sitemap: line."))
    if not site["sitemaps"]:
        findings.append(finding("sitemap-missing", "medium", "No XML sitemap found", "robots.txt Sitemap: lines and /sitemap.xml", "Publish /sitemap.xml and reference it in robots.txt."))
    per_page, titles, descs = [], Counter(), Counter()
    for url_, resp, page in site["pages"]:
        if not page.is_html:
            continue
        f = page_facts(url_, resp, page)
        per_page.append(f)
        titles[f["title"]] += 1
        descs[f["description"]] += 1
        for item in page_findings(f):
            item["evidence"] = item["evidence"] if url_ in item["evidence"] or resp["final_url"] in item["evidence"] else url_ + ": " + item["evidence"]
            findings.append(item)
    facts["pages"] = [{k: f[k] for k in ("url", "status", "title", "description_length", "h1", "words", "jsonld_types")} for f in per_page]
    dup_t = [t for t, n in titles.items() if t and n > 1]
    if dup_t:
        findings.append(finding("duplicate-titles", "medium", "%d titles used on several pages" % len(dup_t), "; ".join(dup_t[:5]), "Give every page a unique title."))
    dup_d = [d for d, n in descs.items() if d and n > 1]
    if dup_d:
        findings.append(finding("duplicate-descriptions", "low", "%d meta descriptions repeated" % len(dup_d), dup_d[0][:120], "Write a unique description per page."))
    return report("seo", url, merge_repeats(findings), facts, ["Public checks show indexing readiness; actual Google indexing needs Search Console evidence (indexing check)."],
                  meta=crawl_meta(site))


# ---------------------------------------------------------------- GEO: AI search readiness
def check_geo(url):
    resp, page = get_page(url)
    if not page:
        return unreachable_report("geo", url, resp)
    rp, text, _status, _ = robots_for(url)
    findings, access = [], {}
    for bot in AI_SEARCH + AI_TRAINING + ["Googlebot", "Bingbot"]:
        access[bot] = rp.can_fetch(bot, resp["final_url"]) if text else True
    blocked = [b for b in AI_SEARCH if not access[b]]
    if blocked:
        findings.append(finding("ai-search-blocked", "high", "AI search crawlers blocked: " + ", ".join(blocked), "robots.txt", "Allow these AI search/user crawlers so AI answers can cite the site."))
    training = [b for b in AI_TRAINING if not access[b]]
    if training:
        findings.append(finding("ai-training-blocked", "info", "AI training crawlers blocked: " + ", ".join(training), "robots.txt", "The owner's choice; it does not stop AI search citations."))
    if not access["Googlebot"] or not access["Bingbot"]:
        findings.append(finding("search-blocked", "high", "Googlebot or Bingbot blocked", "robots.txt", "Allow Googlebot and Bingbot; AI features draw on search indexes."))
    root = "{0.scheme}://{0.netloc}".format(urlparse(resp["final_url"]))
    llms = fetch(root + "/llms.txt")
    has_llms = llms["status"] == 200 and len(llms["body"].strip()) > 50 and "<html" not in llms["body"][:500].lower()
    if not has_llms:
        findings.append(finding("llms-txt", "info", "No /llms.txt (optional)", root + "/llms.txt status %s" % llms["status"],
                                "Optional and experimental: Google states no special AI file is required. No score effect."))
    items, errors = jsonld_items(page)
    types = {str(t) for i in items for t in types_of(i)}
    if errors:
        findings.append(finding("jsonld-invalid", "high", "Structured data does not parse", errors[0], "Fix the JSON-LD syntax."))
    if not types & {"Organization", "LocalBusiness", "Person", "Corporation", "OnlineStore", "ProfessionalService"}:
        findings.append(finding("entity-schema", "medium", "No Organization/LocalBusiness structured data", resp["final_url"],
                                "Add Organization JSON-LD matching the visible business facts (name, url, logo, contact, sameAs)."))
    elif not any(i.get("sameAs") for i in items):
        findings.append(finding("sameas", "low", "Organization has no sameAs links", resp["final_url"], "Add sameAs links to the business's official profiles."))
    raw_words = len(re.findall(r"\w+", page.visible_text))
    if raw_words < 150:
        findings.append(finding("js-only-content", "high", "Little text in the server HTML (%d words)" % raw_words, resp["final_url"], "Render key content on the server (SSR/SSG); many crawlers do not run JavaScript."))
    questions = [h["text"] for h in page.headings if h["text"].endswith("?")]
    if not questions and "FAQPage" not in types:
        findings.append(finding("answer-format", "medium", "No question-style headings or FAQ", resp["final_url"], "Add real customer questions with short, direct, factual answers.", "inferred"))
    signals = {"about_link": any(re.search(r"about", l["raw"] + l["text"], re.I) for l in page.links),
               "updated_date": bool(re.search(r"(updated|modified|published|datePublished|dateModified)", resp["body"], re.I))}
    if not signals["about_link"]:
        findings.append(finding("about-page", "low", "No About page link", resp["final_url"], "Add an About page: who runs the business, credentials, location."))
    if not signals["updated_date"]:
        findings.append(finding("freshness", "low", "No visible published/updated dates", resp["final_url"], "Show 'Last updated' dates on key pages."))
    return report("geo", url, findings, {"crawler_access": access, "llms_txt": has_llms, "schema_types": sorted(types),
                                         "server_html_words": raw_words, "question_headings": questions[:10], "signals": signals},
                  ["Google: established SEO practices apply to its AI features; no special AI markup or file is required. AI citations cannot be guaranteed."],
                  meta={"pages_sampled": 1})


# ---------------------------------------------------------------- schema
def _parses(block):
    try:
        json.loads(block)
        return True
    except ValueError:
        return False


def check_schema(url):
    resp, page = get_page(url)
    if not page:
        return unreachable_report("schema", url, resp)
    items, errors = jsonld_items(page)
    findings = [finding("jsonld-invalid", "high", "JSON-LD block does not parse", e, "Fix the JSON syntax.") for e in errors]
    if not items:
        findings.append(finding("no-schema", "high", "No structured data on the page", resp["final_url"], "Add JSON-LD for the page type, using only facts visible on the page."))
    summary = []
    for item in items:
        for t in types_of(item):
            missing = [p for p in REQUIRED_SCHEMA.get(str(t), []) if not item.get(p)]
            summary.append({"type": t, "missing": missing})
            if missing:
                findings.append(finding("schema-missing-props", "medium", "%s is missing %s" % (t, ", ".join(missing)), resp["final_url"], "Add the missing properties from visible facts."))
    valid_blocks = [b for b in page.jsonld if _parses(b)]
    if valid_blocks and not all("@context" in b for b in valid_blocks):
        findings.append(finding("schema-context", "medium", "JSON-LD block has no @context", resp["final_url"], "Add \"@context\": \"https://schema.org\"."))
    inner = bool(urlparse(resp["final_url"]).path.strip("/"))
    if inner and not any(str(t) == "BreadcrumbList" for i in items for t in types_of(i)):
        findings.append(finding("breadcrumbs", "low", "No BreadcrumbList on an inner page", resp["final_url"], "Add BreadcrumbList."))
    na = () if inner else ("breadcrumbs",)
    if not valid_blocks:
        na = tuple(na) + ("schema_context",)
    return report("schema", url, merge_repeats(findings), {"items": summary, "blocks": len(page.jsonld)},
                  ["Valid markup does not guarantee rich results, stars, prices or FAQs; confirm eligibility with Google's Rich Results Test."],
                  na=na, meta={"pages_sampled": 1})


# ---------------------------------------------------------------- local SEO
PHONE = re.compile(r"(?:\+?\d{1,3}[\s.-]?)?(?:\(\d{1,4}\)[\s.-]?)?\d{2,4}[\s.-]?\d{3,4}[\s.-]?\d{3,4}")


def check_local(url, max_pages):
    site = crawl(url, max_pages)
    if crawl_failed(site):
        return crawl_unreachable("local", url, site)
    findings, phones, local_items, map_embed, contact = [], Counter(), [], False, False
    for _u, _resp, page in site["pages"]:
        for match in PHONE.findall(page.visible_text):
            digits = re.sub(r"\D", "", match)
            if 8 <= len(digits) <= 15:
                phones[digits[-9:]] += 1
        for link in page.links:
            if link["raw"].startswith("tel:"):
                phones[re.sub(r"\D", "", link["raw"])[-9:]] += 1
            if re.search(r"contact", link["raw"] + link["text"], re.I):
                contact = True
        items, _ = jsonld_items(page)
        local_items += [i for i in items if any("Business" in str(t) or str(t) in ("Restaurant", "Store", "Dentist", "MedicalClinic", "ProfessionalService") for t in types_of(i))]
        map_embed = map_embed or any("google.com/maps" in f["src"] or "maps.google" in f["src"] for f in page.iframes) \
            or bool(re.search(r"google\.[a-z.]+/maps|maps\.app\.goo\.gl", " ".join(l["raw"] for l in page.links)))
    if not local_items:
        findings.append(finding("localbusiness-schema", "high", "No LocalBusiness structured data", url, "Add LocalBusiness JSON-LD (name, address or service area, telephone, geo, hours) matching visible facts."))
    else:
        for item in local_items[:3]:
            missing = [p for p in ("name", "address", "telephone", "openingHoursSpecification", "geo") if not item.get(p)]
            if missing:
                findings.append(finding("localbusiness-props", "medium", "LocalBusiness missing " + ", ".join(missing), url, "Complete it from facts on the page."))
    if len(phones) > 1:
        findings.append(finding("nap-phone", "medium", "%d different phone numbers on the site" % len(phones), ", ".join("..." + p for p in list(phones)[:4]),
                                "Use one consistent phone number everywhere, including the Google Business Profile."))
    if not phones:
        findings.append(finding("phone-missing", "medium", "No phone number found", url, "Show a clickable tel: number."))
    if not map_embed:
        findings.append(finding("map-link", "low", "No Google Maps link or embed", url, "Link to the Google Business Profile / Maps location."))
    if not contact:
        findings.append(finding("contact-page", "medium", "No Contact page link", url, "Add a Contact page with address or service area, phone and hours."))
    return report("local", url, merge_repeats(findings), {"distinct_phones": len(phones), "local_schema": len(local_items), "map": map_embed},
                  ["Google Business Profile needs the owner's account: NOT VERIFIED. MOS never claims, publishes or edits a profile."],
                  not_verified=("business_profile",), na=("localbusiness_complete",) if not local_items else (), meta=crawl_meta(site))


# ---------------------------------------------------------------- keywords
def terms(text, n=1):
    words = [w for w in re.findall(r"[a-z][a-z0-9'-]{2,}", text.lower()) if w not in STOP]
    if n == 1:
        return Counter(words)
    return Counter(" ".join(words[i:i + n]) for i in range(len(words) - n + 1))


def check_keywords(url, max_pages):
    site = crawl(url, max_pages)
    if crawl_failed(site):
        return crawl_unreachable("keywords", url, site)
    pages, findings = [], []
    for _u, resp, page in site["pages"]:
        if not page.is_html:
            continue
        focus_text = " ".join([page.title, " ".join(h["text"] for h in page.headings if h["level"] <= 2)])
        body = terms(page.visible_text) + terms(page.visible_text, 2)
        focus = [t for t, _ in (terms(focus_text, 2) + terms(focus_text)).most_common(3)]
        pages.append({"url": resp["final_url"], "title": page.title, "focus_terms": focus, "top_body_terms": [t for t, _ in body.most_common(8)]})
    owners = {}
    for p in pages:
        if p["focus_terms"]:
            owners.setdefault(p["focus_terms"][0], []).append(p["url"])
    for term, urls in [(t, u) for t, u in owners.items() if len(u) > 1][:5]:
        findings.append(finding("cannibalisation", "medium", "Several pages target \"%s\"" % term, ", ".join(urls[:4]), "Give each page one distinct topic, or merge and redirect.", "inferred"))
    for p in pages:
        if p["focus_terms"] and not any(t.split()[0] in " ".join(p["top_body_terms"]) for t in p["focus_terms"]):
            findings.append(finding("focus-not-in-body", "low", "Title topic barely appears in the page text", p["url"], "Use the main topic naturally in the opening text.", "inferred"))
    return report("keywords", url, merge_repeats(findings), {"pages": pages},
                  ["Content-based estimates only. Search volumes need authorised Search Console data; MOS never invents them."],
                  not_verified=("search_demand",), meta=crawl_meta(site))


# ---------------------------------------------------------------- links
def check_links(url, max_pages):
    site = crawl(url, max_pages)
    if crawl_failed(site):
        return crawl_unreachable("links", url, site)
    findings, internal, external, cache = [], set(), set(), {}
    for _src, href, _link in site["edges"]:
        (internal if same_site(href, url) else external).add(href)
    def status(u):
        if u not in cache:
            time.sleep(CRAWL_DELAY / 2)
            r = fetch(u, "HEAD")
            if r["status"] in (403, 405, 501) or (r["status"] is None and not str(r["error"]).startswith("Blocked")):
                r = fetch(u, "GET", limit=65536)
            cache[u] = (r["status"], len(r["redirects"]), r["error"])
        return cache[u]
    crawled = {u: r["status"] for u, r, _ in site["pages"]}
    broken, chains, ext_broken, unknown = [], [], [], []
    for u in sorted(internal)[:300]:
        code, hops, err = (crawled[u], 0, None) if u in crawled else status(u)
        if err:
            unknown.append(u)
        elif code in (401, 403, 429):
            unknown.append(u)
        elif (code or 0) >= 400:
            broken.append((u, code))
        elif hops > 1:
            chains.append(u)
    for u in sorted(external)[:50]:
        code, _, err = status(u)
        if err or code in (401, 403, 429, 999):
            unknown.append(u)
        elif (code or 0) >= 400:
            ext_broken.append((u, code))
    referrers = {}
    for src, href, _ in site["edges"]:
        referrers.setdefault(href, src)
    for u, code in broken[:20]:
        findings.append(finding("broken-internal", "high", "Broken internal link (%s)" % code, "%s (linked from %s)" % (u, referrers.get(u)), "Fix the link or add a 301 redirect."))
    for u, code in ext_broken[:20]:
        findings.append(finding("broken-external", "low", "Broken external link (%s)" % code, "%s (linked from %s)" % (u, referrers.get(u)), "Update or remove the link."))
    for u in chains[:10]:
        findings.append(finding("redirect-chain", "low", "Internal link goes through several redirects", u, "Link to the final URL."))
    insecure = sorted({h for _, h, _ in site["edges"] if h.startswith("http://") and same_site(h, url)})
    if insecure:
        findings.append(finding("http-links", "medium", "%d internal links use http://" % len(insecure), insecure[0], "Change internal links to https://."))
    return report("links", url, merge_repeats(findings), {"internal_links": len(internal), "external_checked": min(len(external), 50),
                                                          "broken_internal": len(broken), "broken_external": len(ext_broken), "not_verified_links": unknown[:20]},
                  ["Links answering 401/403/429/999 or blocked by the network are NOT VERIFIED, never called broken."], meta=crawl_meta(site))


# ---------------------------------------------------------------- security headers (passive)
def tls_days_left(host, port=443):
    if os.environ.get("HTTPS_PROXY") or os.environ.get("https_proxy"):
        return None                                       # a proxy terminates TLS: the real certificate is not visible
    try:
        ctx = ssl.create_default_context()
        with socket.create_connection((host, port), timeout=10) as sock, ctx.wrap_socket(sock, server_hostname=host) as tls:
            return int((ssl.cert_time_to_seconds(tls.getpeercert()["notAfter"]) - time.time()) // 86400)
    except (OSError, ssl.SSLError, KeyError, ValueError):
        return None


def check_headers(url, probe_exposed=False):
    resp, page = get_page(url)
    if not page:
        return unreachable_report("headers", url, resp)
    h, findings, final = resp["headers"], [], resp["final_url"]
    parts = urlparse(final)
    nv, na = [], []
    if parts.scheme != "https":
        findings.append(finding("https", "high", "Final page is not HTTPS", final, "Serve the site over HTTPS only."))
    plain = fetch("http://" + parts.netloc + "/", "HEAD")
    if plain["error"]:
        nv.append("http_redirect")
    elif not str(plain["final_url"]).startswith("https://"):
        findings.append(finding("http-redirect", "high", "http:// does not redirect to https://", "http://%s/ -> %s" % (parts.netloc, plain["final_url"]), "Redirect all HTTP to HTTPS (301)."))
    rules = [("strict-transport-security", "high", "HSTS header missing", "Strict-Transport-Security: max-age=63072000; includeSubDomains"),
             ("content-security-policy", "medium", "Content-Security-Policy missing", "Add a CSP; start in Report-Only mode and list your real sources."),
             ("x-content-type-options", "low", "X-Content-Type-Options missing", "X-Content-Type-Options: nosniff"),
             ("referrer-policy", "low", "Referrer-Policy missing", "Referrer-Policy: strict-origin-when-cross-origin"),
             ("permissions-policy", "low", "Permissions-Policy missing", "Permissions-Policy: camera=(), microphone=(), geolocation=()")]
    for header, sev, title, fix in rules:
        if header not in h:
            findings.append(finding(header, sev, title, final, fix))
    csp = h.get("content-security-policy", "")
    if not csp:
        na.append("csp_inline")
    elif "unsafe-inline" in csp and "script-src" in csp:
        findings.append(finding("csp-unsafe-inline", "low", "CSP allows inline scripts", "script-src ... 'unsafe-inline'", "Move to nonces or hashes when practical."))
    if "x-frame-options" not in h and "frame-ancestors" not in csp:
        findings.append(finding("clickjacking", "medium", "Page can be framed by other sites", final, "Add CSP frame-ancestors 'self' (or X-Frame-Options: SAMEORIGIN)."))
    if (h.get("server") and re.search(r"\d", h["server"])) or h.get("x-powered-by"):
        findings.append(finding("version-leak", "low", "Server reveals software versions", "Server: %s; X-Powered-By: %s" % (h.get("server", ""), h.get("x-powered-by", "")), "Remove version details from headers."))
    if not resp["set_cookies"]:
        na.append("cookie_flags")
    for cookie in resp["set_cookies"]:
        missing = [f for f in ("secure", "httponly", "samesite") if f not in cookie.lower()]
        if missing:
            findings.append(finding("cookie-flags", "medium", "Cookie %s missing %s" % (cookie.split("=", 1)[0], "/".join(missing)), cookie.split("=", 1)[0], "Set Secure; HttpOnly; SameSite=Lax on session cookies."))
    mixed = [s["src"] for s in page.scripts if s["src"].startswith("http://")] + [i["src"] for i in page.images if i["src"].startswith("http://")]
    if mixed and parts.scheme == "https":
        findings.append(finding("mixed-content", "high", "%d resources loaded over http://" % len(mixed), mixed[0], "Load every resource over https://."))
    days = tls_days_left(parts.hostname) if parts.scheme == "https" else None
    if days is None:
        nv.append("certificate")
    elif days < 21:
        findings.append(finding("tls-expiry", "high" if days < 7 else "medium", "TLS certificate expires in %d days" % days, parts.hostname, "Renew the certificate (enable auto-renewal)."))
    exposed = []
    if probe_exposed:
        root = "{0.scheme}://{0.netloc}".format(parts)
        for path, marker in (("/.env", r"^[A-Z_]{3,}="), ("/.git/config", r"\[core\]"), ("/.DS_Store", "Bud1"), ("/.vercel/project.json", "projectId")):
            r = fetch(root + path, "GET", limit=4096)
            if r["status"] == 200 and re.search(marker, r["body"], re.M):
                exposed.append(path)
                findings.append(finding("exposed-file", "high", "Sensitive file is public: " + path, root + path, "Remove it from the deployment and rotate any secret it held."))
    else:
        nv.append("exposed_files")
    if fetch("{0.scheme}://{0.netloc}/.well-known/security.txt".format(parts), "GET", limit=4096)["status"] != 200:
        findings.append(finding("security-txt", "info", "No /.well-known/security.txt", final, "Optional: publish a security contact (RFC 9116)."))
    return report("headers", url, findings, {"headers": {k: h[k] for k in sorted(h) if k in {r[0] for r in rules} or k in ("x-frame-options", "server", "x-powered-by")},
                                             "cookies": [c.split("=", 1)[0] for c in resp["set_cookies"]], "tls_days_left": days, "exposed": exposed},
                  ["Passive, read-only checks of what the site serves: no attacks, logins or form submissions."]
                  + ([] if probe_exposed else ["Exposed-file check NOT VERIFIED: add --probe-exposed only for a site the user owns."]),
                  not_verified=nv, na=na, meta={"pages_sampled": 1})


# ---------------------------------------------------------------- privacy
def check_privacy(url):
    resp, page = get_page(url)
    if not page:
        return unreachable_report("privacy", url, resp)
    body, findings, nv, na = resp["body"].lower(), [], [], []
    trackers = sorted({name for domain, name in TRACKERS.items() if domain in body})
    consent = sorted({name for key, name in CONSENT_TOOLS.items() if key in body})
    banner_text = bool(re.search(r"(we use cookies|cookie (settings|preferences|policy)|accept (all )?cookies|manage cookies)", body))
    if trackers and not consent and not banner_text:
        findings.append(finding("trackers-without-consent", "high", "Tracking scripts load with no consent banner", ", ".join(trackers), "Add a consent banner and load trackers only after the visitor agrees."))
    elif trackers:
        nv.append("tracker_consent")
        findings.append(finding("verify-consent-gating", "info", "Trackers and a consent tool are both present", ", ".join(trackers), "Confirm in a browser that trackers start only after consent."))
    links = " ".join((l["raw"] + " " + l["text"]).lower() for l in page.links)
    if "privacy" not in links:
        findings.append(finding("privacy-policy", "high", "No privacy policy link", resp["final_url"], "Link a privacy policy from every page footer."))
    if "terms" not in links:
        findings.append(finding("terms", "low", "No terms of service link", resp["final_url"], "Add terms of service if you sell or offer accounts."))
    pre = [c.split("=", 1)[0] for c in resp["set_cookies"] if not re.match(r"(?i)(__host-|__secure-)?(session|csrf|xsrf|__vercel|cf_|__cf)", c)]
    if pre:
        findings.append(finding("cookies-before-consent", "medium", "Cookies set on the first response", ", ".join(pre[:5]), "Set only strictly necessary cookies before consent."))
    if not page.forms:
        na.append("form_notice")
    elif not re.search(r"privacy|consent|agree", body):
        findings.append(finding("form-notice", "medium", "Form collects data without a privacy notice nearby", resp["final_url"], "Add a short notice and privacy-policy link next to forms."))
    return report("privacy", url, findings, {"trackers": trackers, "consent_tools": consent, "cookie_banner_text": banner_text,
                                             "cookies": [c.split("=", 1)[0] for c in resp["set_cookies"]]},
                  ["Static first-page view; flags issues for Australian Privacy Act / GDPR assessment. Not legal advice or certification."],
                  not_verified=nv, na=na, meta={"pages_sampled": 1})


# ---------------------------------------------------------------- email authentication (DNS over HTTPS)
def dns_txt(name, rtype="TXT"):
    last = None
    for endpoint in ("https://dns.google/resolve?name=%s&type=%s", "https://cloudflare-dns.com/dns-query?name=%s&type=%s"):
        try:
            req = Request(endpoint % (quote(name), rtype), headers={"accept": "application/dns-json", "User-Agent": UA})
            with build_opener().open(req, timeout=TIMEOUT) as resp:
                data = json.loads(resp.read(200000))
            return [a.get("data", "").replace('" "', "").strip('"') for a in data.get("Answer", []) if a.get("type") in (16, 15, 5)], None
        except (URLError, OSError, ValueError) as err:
            last = str(err)[:120]
    return [], last


def check_email(domain, selector=None):
    domain = (urlparse(domain).hostname if "://" in domain else domain).strip().lower().removeprefix("www.")
    if not re.fullmatch(r"[a-z0-9.-]+\.[a-z]{2,}", domain or ""):
        raise SystemExit(json.dumps({"error": "invalid domain"}))
    if selector and not re.fullmatch(r"[A-Za-z0-9._-]{1,63}", selector):
        raise SystemExit(json.dumps({"error": "invalid DKIM selector"}))
    findings, nv, na = [], [], []
    mx, err = dns_txt(domain, "MX")
    txt, err2 = dns_txt(domain)
    if err and err2:
        return report("email", domain, [], {}, ["DNS-over-HTTPS unreachable: %s" % err], not_verified=tuple(RUBRIC["email"]))
    spf = [t for t in txt if t.lower().startswith("v=spf1")]
    dmarc = [t for t in dns_txt("_dmarc." + domain)[0] if t.lower().startswith("v=dmarc1")]
    if not mx:
        findings.append(finding("mx", "medium", "No MX records", domain, "Add MX records if this domain should receive email."))
    if not spf:
        findings.append(finding("spf-missing", "high", "No SPF record", domain, "Add TXT: v=spf1 include:<your senders> ~all (Google: include:_spf.google.com)."))
        na += ["spf_single", "spf_strict", "spf_lookups"]
    elif len(spf) > 1:
        findings.append(finding("spf-multiple", "high", "Several SPF records", " | ".join(spf), "Merge into one SPF record."))
    elif spf[0].rstrip().endswith("+all"):
        findings.append(finding("spf-open", "high", "SPF allows anyone (+all)", spf[0], "End with ~all or -all."))
    elif len(re.findall(r"\b(include:|a:|mx\b|ptr|exists:|redirect=)", spf[0])) > 9:
        findings.append(finding("spf-lookups", "medium", "SPF may exceed 10 DNS lookups", spf[0], "Remove unused includes."))
    if not dmarc:
        findings.append(finding("dmarc-missing", "high", "No DMARC record", "_dmarc." + domain, "Add TXT at _dmarc: v=DMARC1; p=none; rua=mailto:<reports address>, then move to p=quarantine."))
        na.append("dmarc_enforced")
    elif re.search(r"p=none", dmarc[0], re.I):
        findings.append(finding("dmarc-none", "medium", "DMARC policy is p=none (monitor only)", dmarc[0], "Move to p=quarantine, then reject, once reports show real mail passes."))
    dkim_found = None
    if selector:
        dkim_found = bool([t for t in dns_txt("%s._domainkey.%s" % (selector, domain))[0] if "p=" in t or "k=rsa" in t.lower()])
        if not dkim_found:
            findings.append(finding("dkim-missing", "high", "No DKIM key at selector '%s'" % selector, "%s._domainkey.%s" % (selector, domain), "Publish the DKIM key your mail provider gives you for this selector."))
    else:
        nv.append("dkim")
    return report("email", domain, findings, {"mx": mx, "spf": spf, "dmarc": dmarc, "dkim_selector": selector, "dkim_found": dkim_found},
                  ["DKIM is checked only for a known selector (--dkim-selector, from the mail provider); without one it is NOT VERIFIED, never assumed missing.",
                   "DNS authentication checks do not prove inbox delivery."],
                  not_verified=nv, na=na, meta={"resolver": "DNS over HTTPS (dns.google, Cloudflare fallback)"})


# ---------------------------------------------------------------- browser helper (own script, fixed arguments)
def browser(mode, url, timeout=300):
    """Run this plugin's browser-check.js when Node + Playwright are available. Returns its JSON or None."""
    script = HERE / "browser-check.js"
    if not shutil.which("node") or not script.is_file():
        return None
    args = ["node", str(script), mode, url] + (["--allow-private"] if ALLOW_PRIVATE else [])
    try:
        proc = subprocess.run(args, capture_output=True, text=True, timeout=timeout)
        data = json.loads(proc.stdout)
    except (OSError, subprocess.SubprocessError, ValueError):
        return None
    return None if data.get("error") else data


# ---------------------------------------------------------------- speed
def check_speed(url, use_browser=True):
    key = os.environ.get("PAGESPEED_API_KEY", "")
    findings, facts, notes, nv = [], {}, [], []
    resp, page = get_page(url)
    if not page:
        return unreachable_report("speed", url, resp)
    lab_done = field_done = psi_done = False
    for strategy in ("mobile", "desktop"):
        api = ("https://www.googleapis.com/pagespeedonline/v5/runPagespeed?url=%s&strategy=%s&category=performance"
               % (quote(resp["final_url"], safe=""), strategy)) + ("&key=" + quote(key) if key else "")
        try:
            with build_opener().open(Request(api, headers={"User-Agent": UA}), timeout=90) as r:
                data = json.loads(r.read(8_000_000))
        except HTTPError as err:
            notes.append("PageSpeed Insights %s: HTTP %s%s" % (strategy, err.code, " (free quota exhausted: set PAGESPEED_API_KEY, free from Google Cloud)" if err.code == 429 else ""))
            continue
        except (URLError, OSError, ValueError) as err:
            notes.append("PageSpeed Insights %s unavailable: %s" % (strategy, str(err)[:100]))
            continue
        psi_done = True
        lh = data.get("lighthouseResult", {})
        audits = lh.get("audits", {})
        perf = lh.get("categories", {}).get("performance", {}).get("score")
        field = data.get("loadingExperience", {}).get("metrics", {})
        facts["pagespeed_" + strategy] = {"lighthouse_performance": None if perf is None else round(perf * 100),
                                          "lighthouse_version": lh.get("lighthouseVersion"), "environment": "Google PageSpeed Insights (lab)",
                                          "lab": {k: audits.get(k, {}).get("displayValue") for k in ("largest-contentful-paint", "cumulative-layout-shift", "total-blocking-time", "first-contentful-paint")},
                                          "field_p75": {k: v.get("percentile") for k, v in field.items()}, "field_overall": data.get("loadingExperience", {}).get("overall_category")}
        if perf is not None:
            lab_done = True
            if perf < 0.9:
                findings.append(finding("lighthouse-" + strategy, "high" if perf < 0.5 else "medium", "Lighthouse performance %d (%s, lab)" % (round(perf * 100), strategy), url, "Fix the top opportunities; target 90+."))
        if field:
            field_done = True
            for metric, limit, label in (("LARGEST_CONTENTFUL_PAINT_MS", 2500, "LCP"), ("INTERACTION_TO_NEXT_PAINT", 200, "INP"), ("CUMULATIVE_LAYOUT_SHIFT_SCORE", 10, "CLS")):
                value = field.get(metric, {}).get("percentile")
                if value is not None and value > limit:
                    findings.append(finding("field-" + label.lower() + "-" + strategy, "high", "Real users: %s p75 %s (%s)" % (label, value if label != "CLS" else value / 100, strategy), url, "Fix the matching lab issues; field data updates over 28 days."))
        for a in sorted((a for a in audits.values() if a.get("details", {}).get("type") == "opportunity" and (a.get("details", {}).get("overallSavingsMs") or 0) > 300),
                        key=lambda a: -a["details"]["overallSavingsMs"])[:4]:
            findings.append(finding("psi-" + a.get("id", "opportunity"), "medium", "%s (%s, saves ~%d ms)" % (a.get("title"), strategy, a["details"]["overallSavingsMs"]), a.get("displayValue", ""), a.get("description", "")[:220]))
    if not lab_done and use_browser:
        lab = browser("speed", resp["final_url"])
        if lab:
            lab_done = True
            facts["browser_lab"] = dict(lab["facts"], environment="local headless Chromium (browser-check.js %s) on this computer, mobile throttling" % lab.get("version"))
            for f in lab["findings"]:
                findings.append(dict(f, id="lab-" + f["id"]))
            notes.append("Lab metrics measured locally in Chromium because PageSpeed was unavailable; environment-dependent, not real-user Core Web Vitals.")
    if not lab_done:
        nv.append("lab_performance")
        notes.append("Lab performance NOT VERIFIED: PageSpeed unavailable and Node + Playwright not found for a local run.")
    if not field_done:
        nv.append("field_core_web_vitals")
        notes.append("Real-user Core Web Vitals NOT VERIFIED (no PageSpeed field data: no key/quota, or too few real-user samples). A lab score is not a substitute.")
    if not psi_done:
        nv.append("performance_opportunities")
    assets, total = [], resp["bytes"]
    for src in ([s["src"] for s in page.scripts] + page.styles + [i["src"] for i in page.images])[:30]:
        r = fetch(src, "HEAD")
        size = int(r["headers"].get("content-length") or 0)
        total += size
        assets.append({"url": src[:160], "bytes": size})
    encoding = fetch(resp["final_url"], "HEAD", accept_encoding=True)["headers"].get("content-encoding", "none")
    facts["server"] = {"ttfb_ms": resp["ttfb_ms"], "html_bytes": resp["bytes"], "assets_checked": len(assets), "approx_total_bytes": total,
                       "blocking_scripts": sum(1 for s in page.scripts if not s["async"]), "compression": encoding}
    if (resp["ttfb_ms"] or 0) > 800:
        findings.append(finding("ttfb", "high", "Slow server response (%d ms)" % resp["ttfb_ms"], url, "Use static/edge rendering or caching; aim under 800 ms."))
    if total > 2_500_000:
        findings.append(finding("page-weight", "high", "Heavy page (~%.1f MB)" % (total / 1e6), url, "Compress and resize images, lazy-load media, remove unused scripts."))
    big = [a for a in assets if a["bytes"] > 300_000]
    if big:
        findings.append(finding("large-assets", "medium", "%d files over 300 KB" % len(big), big[0]["url"], "Compress or lazy-load them."))
    if facts["server"]["blocking_scripts"] > 3:
        findings.append(finding("blocking-scripts", "medium", "%d render-blocking scripts" % facts["server"]["blocking_scripts"], url, "Add defer/async."))
    if encoding == "none" and resp["bytes"] > 20000:
        findings.append(finding("compression", "medium", "HTML not compressed", url, "Enable gzip or brotli."))
    if [i for i in page.images if not i["width"] or not i["height"]]:
        findings.append(finding("img-dimensions", "low", "Images without width/height", url, "Set width and height to prevent layout shift."))
    return report("speed", url, findings, facts, notes, not_verified=nv, meta={"pages_sampled": 1, "pagespeed_key": bool(key)})


# ---------------------------------------------------------------- accessibility
def check_a11y(url, use_browser=True):
    resp, page = get_page(url)
    if not page:
        return unreachable_report("a11y", url, resp)
    findings, na, nv, notes, facts = [], [], ["keyboard_and_screen_reader"], [], {}
    if not page.lang:
        findings.append(finding("html-lang", "medium", "Page language not set (WCAG 3.1.1)", url, "Add lang to <html>."))
    missing_alt = [i["src"] for i in page.images if i["alt"] is None]
    if missing_alt:
        findings.append(finding("img-alt", "high", "%d images without alt (WCAG 1.1.1)" % len(missing_alt), missing_alt[0][:160], "Add alt text; alt=\"\" for decorative images."))
    if not page.inputs:
        na.append("form_labels")
    unlabeled = [i for i in page.inputs if not i["aria"] and (not i["id"] or i["id"] not in page.labels)]
    if unlabeled:
        findings.append(finding("form-labels", "high", "%d form fields without a label (WCAG 1.3.1/4.1.2)" % len(unlabeled), ", ".join(str(i["name"] or i["type"]) for i in unlabeled[:5]), "Add <label for> or aria-label."))
    empty_links = [l["href"] for l in page.links if not l["text"] and not l["aria"]]
    if empty_links:
        findings.append(finding("link-name", "medium", "%d links with no text (WCAG 2.4.4)" % len(empty_links), empty_links[0][:160], "Give icon links an aria-label."))
    if [b for b in page.buttons if not b["text"].strip() and not b["aria"]]:
        findings.append(finding("button-name", "medium", "Buttons with no accessible name", url, "Add visible text or aria-label."))
    levels = [h["level"] for h in page.headings]
    if levels and (levels[0] != 1 or any(b - a > 1 for a, b in zip(levels, levels[1:]))):
        findings.append(finding("heading-order", "low", "Heading levels skip or do not start at H1", str(levels[:12]), "Use H1, then H2, H3 in order."))
    if page.viewport and re.search(r"user-scalable\s*=\s*(no|0)|maximum-scale\s*=\s*1(\.0)?\b", page.viewport):
        findings.append(finding("zoom-disabled", "high", "Pinch-zoom disabled (WCAG 1.4.4)", page.viewport, "Remove user-scalable=no and maximum-scale=1."))
    if page.tabindex_positive:
        findings.append(finding("tabindex", "low", "%d elements with positive tabindex" % page.tabindex_positive, url, "Use tabindex 0 or -1 only."))
    if not page.iframes:
        na.append("iframe_titles")
    elif [f for f in page.iframes if not f["title"]]:
        findings.append(finding("iframe-title", "medium", "Iframes without title", url, "Add a title to each iframe."))
    if page.autoplay:
        findings.append(finding("autoplay", "medium", "Media autoplays with sound", url, "Do not autoplay audio."))
    if not re.search(r"skip to (main )?content|#main|#content", resp["body"], re.I):
        findings.append(finding("skip-link", "low", "No 'skip to content' link", url, "Add a skip link as the first focusable element."))
    scan = browser("a11y", resp["final_url"]) if use_browser else None
    if scan:
        facts["axe"] = scan["facts"]
        for f in scan["findings"]:
            findings.append(dict(f, id="axe-" + f["id"]))
        notes.append("axe-core scan in headless Chromium at 1280px desktop, 768px tablet and 375px mobile widths.")
    else:
        nv.append("automated_wcag_scan")
        notes.append("Automated WCAG scan (contrast, ARIA, focus) NOT VERIFIED: Node + Playwright not available.")
    return report("a11y", url, findings, dict(facts, images=len(page.images), form_fields=len(page.inputs), heading_levels=levels[:20]),
                  notes + ["Keyboard-only and screen-reader checks need a person: NOT VERIFIED. This report does not certify WCAG compliance."],
                  not_verified=nv, na=na, meta={"pages_sampled": 1, "widths": [1280, 768, 375] if scan else []})


# ---------------------------------------------------------------- PWA / app readiness
def check_pwa(url):
    resp, page = get_page(url)
    if not page:
        return unreachable_report("pwa", url, resp)
    findings, manifest, na, nv = [], {}, [], []
    if not resp["final_url"].startswith("https://"):
        findings.append(finding("https", "high", "Not HTTPS", resp["final_url"], "Installable apps require HTTPS."))
    if not page.manifest:
        findings.append(finding("manifest-missing", "high", "No web app manifest", resp["final_url"], "Add <link rel=\"manifest\"> with name, short_name, start_url, display, icons, theme_color."))
        na += ["manifest_valid", "manifest_fields", "icons", "maskable_icon"]
    else:
        m = fetch(page.manifest)
        try:
            manifest = json.loads(m["body"]) if m["status"] == 200 else {}
        except ValueError:
            findings.append(finding("manifest-invalid", "high", "Manifest is not valid JSON", page.manifest, "Fix the manifest JSON."))
        for key in ("name", "short_name", "start_url", "display", "icons"):
            if not manifest.get(key):
                findings.append(finding("manifest-" + key, "medium", "Manifest missing " + key, page.manifest, "Add %s." % key))
        icons = [i for i in manifest.get("icons", []) if isinstance(i, dict)]
        sizes = " ".join(str(i.get("sizes", "")) for i in icons)
        for need in ("192x192", "512x512"):
            if need not in sizes:
                findings.append(finding("icon-" + need, "medium", "No %s icon in manifest" % need, page.manifest, "Add a %s PNG icon." % need))
        if not any("maskable" in str(i.get("purpose", "")) for i in icons):
            findings.append(finding("maskable", "low", "No maskable icon", page.manifest, "Add an icon with purpose: maskable."))
    if not any("apple-touch-icon" in i["rel"] for i in page.icons):
        findings.append(finding("apple-touch-icon", "medium", "No apple-touch-icon", resp["final_url"], "Add a 180x180 apple-touch-icon."))
    if "theme-color" not in page.meta:
        findings.append(finding("theme-color", "low", "No theme-color meta", resp["final_url"], "Add <meta name=\"theme-color\">."))
    if not re.search(r"serviceWorker\.register", resp["body"]):
        nv.append("service_worker")                       # may be registered from a bundled script: confirm in a browser
    return report("pwa", url, findings, {"manifest_url": page.manifest, "manifest_keys": sorted(manifest)},
                  ["Installability only. App Store / Google Play acceptance remains NOT VERIFIED until store review."], not_verified=nv, na=na, meta={"pages_sampled": 1})


# ---------------------------------------------------------------- conversion
def check_conversion(url):
    resp, page = get_page(url)
    if not page:
        return unreachable_report("conversion", url, resp)
    findings, na = [], []
    actions = [l["text"] for l in page.links if CTA_WORDS.search(l["text"])] + [b["text"] for b in page.buttons if CTA_WORDS.search(b["text"])]
    if not actions:
        findings.append(finding("no-cta", "high", "No clear call to action", resp["final_url"], "Add one primary action near the top.", "inferred"))
        na += ["cta_early", "cta_focus"]
    elif not CTA_WORDS.search(page.visible_text[:1200]):
        findings.append(finding("cta-late", "medium", "First call to action appears late on the page", actions[0][:80], "Put the primary action in the first mobile screen.", "inferred"))
    if len(set(a.lower() for a in actions)) > 6:
        findings.append(finding("too-many-ctas", "low", "%d different calls to action" % len(set(actions)), ", ".join(list(dict.fromkeys(actions))[:6]), "Focus on one primary and one secondary action.", "inferred"))
    h1 = [h["text"] for h in page.headings if h["level"] == 1]
    if not h1 or len(h1[0].split()) < 3:
        findings.append(finding("value-prop", "medium", "Headline does not state a clear benefit", str(h1[:1]), "Say who it is for and the outcome.", "inferred"))
    if not page.forms:
        na.append("form_length")
    elif len(page.inputs) > 6:
        findings.append(finding("long-form", "medium", "Form asks for %d fields" % len(page.inputs), resp["final_url"], "Ask only for what you need now.", "inferred"))
    body = resp["body"].lower()
    trust = {"testimonials": bool(re.search(r"testimonial|review|what (our )?(customers|clients) say|★|rating", body)),
             "guarantee": bool(re.search(r"guarantee|refund|money.back|no risk", body)),
             "contact": bool(re.search(r"tel:|mailto:|contact", body)), "pricing": bool(re.search(r"\$\s?\d|price|pricing|aud|usd", body))}
    for key, fid, sev, title, fix in (("testimonials", "social-proof", "medium", "No reviews or testimonials visible", "Add real customer quotes or a review rating near the call to action."),
                                      ("guarantee", "risk-reversal", "low", "No guarantee or refund information", "State the refund policy near the buy button."),
                                      ("contact", "contact", "medium", "No visible contact method", "Show a phone, email or contact link."),
                                      ("pricing", "pricing", "low", "No pricing information", "Show pricing or 'from $X'.")):
        if not trust[key]:
            findings.append(finding(fid, sev, title, resp["final_url"], fix, "inferred"))
    return report("conversion", url, findings, {"calls_to_action": list(dict.fromkeys(actions))[:10], "form_fields": len(page.inputs), "trust_signals": trust, "h1": h1[:1]},
                  ["Heuristics: recommend measurable experiments; real effect needs analytics or an A/B test. No sales promises."], na=na, meta={"pages_sampled": 1})


# ---------------------------------------------------------------- indexing
def check_indexing(url, max_pages):
    site = crawl(url, max_pages)
    if crawl_failed(site):
        return crawl_unreachable("indexing", url, site)
    findings, rp = [], site["robots"]
    target = site["pages"][0][1]
    if site["robots_text"] and not rp.can_fetch("Googlebot", target["final_url"]):
        findings.append(finding("robots-blocks", "high", "robots.txt blocks Googlebot from this URL", target["final_url"], "Remove the Disallow rule for public pages."))
    if target["status"] != 200:
        findings.append(finding("status", "high", "URL does not return 200", "%s -> %s" % (url, target["status"]), "Serve the page or redirect it."))
    indexable = []
    for _u, resp, page in site["pages"]:
        if not page.is_html or resp["status"] != 200:
            continue
        robots = (page.meta.get("robots", "") + resp["headers"].get("x-robots-tag", "")).lower()
        if "noindex" in robots:
            findings.append(finding("noindex", "high", "noindex", resp["final_url"], "Remove noindex if the page should be in search (private pages can keep it)."))
            continue
        indexable.append(resp["final_url"])
        if page.canonical and urldefrag(page.canonical)[0].rstrip("/") != resp["final_url"].rstrip("/"):
            c = fetch(page.canonical, "HEAD")
            if not same_site(page.canonical, url) or c["status"] != 200 or c["redirects"]:
                findings.append(finding("canonical-conflict", "high", "Canonical points to another site, a redirect or an error",
                                        "%s -> %s (status %s)" % (resp["final_url"], page.canonical, c["status"]), "Point the canonical to a live, final URL on this site (usually itself)."))
        if len(resp["redirects"]) > 1:
            findings.append(finding("redirect-chain", "low", "Several redirects before the page", resp["final_url"], "Link to the final URL."))
    if not site["sitemaps"]:
        findings.append(finding("sitemap-missing", "medium", "No XML sitemap", url, "Publish /sitemap.xml and reference it in robots.txt."))
    listed = {u.rstrip("/") for u in site["sitemap_list"]}
    foreign = sorted(u for u in listed if not same_site(u, url))
    if foreign:
        findings.append(finding("sitemap-bad-url", "high", "%d sitemap URLs are on another host" % len(foreign), "; ".join(foreign[:3]),
                                "List this site's own final URLs (e.g. after a domain change, update the sitemap and robots.txt Sitemap: line)."))
    listed = {u for u in listed if same_site(u, url)}
    bad = []
    for u in sorted(listed)[:40]:
        r = fetch(u, "HEAD")
        if r["status"] != 200 or r["redirects"]:
            bad.append("%s (%s%s)" % (u, r["status"], ", redirects" if r["redirects"] else ""))
    if bad:
        findings.append(finding("sitemap-bad-url", "medium", "%d sitemap URLs are not live final pages" % len(bad), "; ".join(bad[:5]), "List only final, 200, indexable URLs in the sitemap."))
    missing = [u for u in indexable if u.rstrip("/") not in listed and urlparse(u)._replace(netloc=urlparse(url).netloc).geturl().rstrip("/") not in listed]
    if site["sitemaps"] and missing:
        findings.append(finding("sitemap-coverage", "low", "%d crawled indexable pages are not in the sitemap" % len(missing), "; ".join(missing[:5]), "Add them to the sitemap."))
    return report("indexing", url, merge_repeats(findings), {"indexable_pages": indexable[:50], "sitemap_urls": len(listed)},
                  ["Verified Google index status needs authorised Search Console URL Inspection: NOT VERIFIED here."],
                  not_verified=("google_index_status",), na=() if site["sitemaps"] else ("sitemap_urls_clean", "sitemap_coverage"), meta=crawl_meta(site))


# ---------------------------------------------------------------- hreflang
HREFLANG = re.compile(r"^(x-default|[a-z]{2,3}(-[A-Za-z]{4})?(-([A-Za-z]{2}|\d{3}))?)$")


def check_hreflang(url, max_pages):
    site = crawl(url, max_pages)
    if crawl_failed(site):
        return crawl_unreachable("hreflang", url, site)
    findings, groups, langs, na, notes = [], {}, Counter(), [], []
    pages = [(resp["final_url"], page) for _u, resp, page in site["pages"] if page.is_html and resp["status"] == 200]
    by_url = {u.rstrip("/"): p for u, p in pages}
    for u, page in pages:
        langs[(page.lang or "").lower()] += 1
        if not page.lang:
            findings.append(finding("lang-missing", "medium", "<html> has no lang", u, "Add lang to <html>."))
        if page.hreflang:
            groups[u] = page.hreflang
        if page.lang and page.lang.split("-")[0].lower() in RTL_LANGS and (page.dir or "").lower() != "rtl":
            findings.append(finding("rtl-dir", "high", "Right-to-left language without dir=\"rtl\"", "%s (lang=%s)" % (u, page.lang), "Add dir=\"rtl\" to <html> for Hebrew/Arabic pages and check the mirrored layout."))
    if not any(l.split("-")[0] in RTL_LANGS for l in langs if l):
        na.append("rtl_direction")
    if not groups:
        na += ["valid_codes", "reciprocal", "self_reference", "x_default", "canonical_alignment", "lang_matches"]
        notes.append("No hreflang annotations found: fine for a single-language site.")
    for u, alts in groups.items():
        codes = [a["lang"] for a in alts]
        invalid = [c for c in codes if not HREFLANG.match(c)]
        if invalid:
            findings.append(finding("hreflang-code", "high", "Invalid hreflang codes: " + ", ".join(invalid), u, "Use ISO 639-1 language (+ optional ISO 3166 region), e.g. en-AU, he-IL, ar."))
        if not any(a["href"].rstrip("/") == u.rstrip("/") for a in alts):
            findings.append(finding("hreflang-self", "medium", "Page does not list itself in hreflang", u, "Include a self-referencing hreflang entry."))
        if "x-default" not in [c.lower() for c in codes]:
            findings.append(finding("hreflang-x-default", "low", "No x-default", u, "Add hreflang=\"x-default\" for the fallback page."))
        for a in alts:
            if a["href"].rstrip("/") == u.rstrip("/"):
                continue
            target = by_url.get(a["href"].rstrip("/"))
            if target is None:
                target_resp = fetch(a["href"])
                if target_resp["status"] != 200:
                    findings.append(finding("hreflang-return", "high", "hreflang points to a page that is not live", "%s -> %s (%s)" % (u, a["href"], target_resp["status"]), "Point to live, final URLs."))
                    continue
                target = parse(target_resp["final_url"], target_resp["body"])
            if not any(b["href"].rstrip("/") == u.rstrip("/") for b in target.hreflang):
                findings.append(finding("hreflang-return", "high", "Missing return link", "%s -> %s does not link back" % (u, a["href"]), "Alternates must link to each other (reciprocal)."))
            if target.canonical and target.canonical.rstrip("/") != a["href"].rstrip("/"):
                findings.append(finding("hreflang-canonical", "medium", "hreflang URL is not its own canonical", "%s canonical -> %s" % (a["href"], target.canonical), "hreflang must point to canonical URLs."))
            if a["lang"].lower() != "x-default" and target.lang and target.lang.split("-")[0].lower() != a["lang"].split("-")[0].lower():
                findings.append(finding("lang-mismatch", "medium", "hreflang %s but page lang=%s" % (a["lang"], target.lang), a["href"], "Make <html lang> match the annotated language."))
    return report("hreflang", url, merge_repeats(findings), {"languages": dict(langs), "pages_with_hreflang": len(groups)},
                  notes + ["RTL layout mirroring (navigation, icons, forms) needs a visual check: run mobile-check on the RTL pages."],
                  na=na, meta=crawl_meta(site))


# ---------------------------------------------------------------- content trust
def check_content_trust(url):
    resp, page = get_page(url)
    if not page:
        return unreachable_report("content-trust", url, resp)
    findings, nv, na = [], [], []
    items, _ = jsonld_items(page)
    authors = [i.get("author") for i in items if i.get("author")]
    byline = re.search(r"\b(by|written by|reviewed by|author)\s*:?\s+[A-Z][a-z]+ [A-Z]", page.visible_text)
    if not (authors or byline or page.meta.get("author") or any("author" in l["rel"] for l in page.links)):
        findings.append(finding("author", "medium", "No identifiable author", resp["final_url"], "Show who wrote the content, with a short bio or credentials (and author in JSON-LD)."))
    if not re.search(r"(datePublished|dateModified|last (updated|reviewed)|published on|updated on)", resp["body"], re.I):
        findings.append(finding("dates", "medium", "No published, updated or review date", resp["final_url"], "Show 'Published' and 'Last reviewed' dates."))
    external = [l for l in page.links if l["href"].startswith("http") and not same_site(l["href"], url)
                and not re.search(r"facebook|instagram|twitter|x\.com|linkedin|youtube|tiktok|pinterest", l["href"])]
    if len(external) < 2:
        findings.append(finding("sources", "low", "Few or no cited sources (%d)" % len(external), resp["final_url"], "Link to the primary sources behind factual claims.", "inferred"))
    links = " ".join((l["raw"] + " " + l["text"]).lower() for l in page.links)
    if "about" not in links or "contact" not in links:
        findings.append(finding("about-contact", "low", "About or Contact link missing", resp["final_url"], "Link both from every page."))
    claims = sorted({m.group(0).lower() for m in CLAIMS.finditer(page.visible_text)})
    if claims:
        findings.append(finding("claims", "medium", "Absolute or unsupported claims: " + ", ".join(claims[:6]), resp["final_url"],
                                "Support each claim with a cited source or soften it; never promise outcomes.", "inferred"))
    health_terms = len(HEALTH.findall(page.visible_text))
    if health_terms >= 3:
        nv.append("expert_review")
        findings.append(finding("health-review-needed", "info", "Health content detected (%d health terms)" % health_terms, resp["final_url"],
                                "Claims need review by a qualified clinician. MOS does not create medical authority or certify accuracy."))
    else:
        na.append("expert_review")
    return report("content-trust", url, findings, {"author_signals": bool(authors or byline), "external_sources": len(external), "claims": claims,
                                                   "health_content": health_terms >= 3},
                  ["Signals of trustworthiness only: MOS cannot verify credentials or certify factual accuracy."],
                  not_verified=nv, na=na, meta={"pages_sampled": 1})


# ---------------------------------------------------------------- forms
def check_forms(url):
    resp, page = get_page(url)
    if not page:
        return unreachable_report("forms", url, resp)
    if not page.forms:
        return report("forms", url, [], {"forms": 0}, ["No forms on this page: nothing to score."], na=tuple(RUBRIC["forms"]), meta={"pages_sampled": 1})
    findings = []
    unlabeled = [i for i in page.inputs if not i["aria"] and (not i["id"] or i["id"] not in page.labels)]
    if unlabeled:
        findings.append(finding("form-labels", "high", "%d fields without a label" % len(unlabeled), ", ".join(i["name"] or i["type"] for i in unlabeled[:5]), "Add <label for> to every field (placeholders are not labels)."))
    if re.search(r"required|\*", page.visible_text, re.I) and not any(i["required"] for i in page.inputs):
        findings.append(finding("required-marking", "low", "Required fields not marked in code", resp["final_url"], "Add required / aria-required so errors are announced."))
    wrong = [i["name"] for i in page.inputs if i["type"] == "text" and re.search(r"e-?mail|phone|tel|mobile", i["name"] + " " + i["placeholder"], re.I)]
    if wrong:
        findings.append(finding("input-types", "medium", "Email/phone fields use type=text", ", ".join(wrong[:5]), "Use type=\"email\" and type=\"tel\" for correct mobile keyboards and validation."))
    personal = [i for i in page.inputs if re.search(r"name|e-?mail|phone|tel|address|postcode|zip", i["name"], re.I)]
    if personal and not any(i["autocomplete"] for i in personal):
        findings.append(finding("autocomplete", "low", "No autocomplete on personal-detail fields", ", ".join(i["name"] for i in personal[:5]), "Add autocomplete=\"name\", \"email\", \"tel\" etc. (WCAG 1.3.5)."))
    insecure = [f["action"] for f in page.forms if f["action"].startswith("http://")]
    if insecure:
        findings.append(finding("insecure-action", "high", "Form submits over http://", insecure[0], "Submit forms over HTTPS only."))
    if not (re.search(r"recaptcha|hcaptcha|turnstile|friendlycaptcha", resp["body"], re.I) or page.honeypot):
        findings.append(finding("spam-protection", "low", "No visible spam protection", resp["final_url"],
                                "Add a honeypot field or a privacy-friendly CAPTCHA (e.g. Cloudflare Turnstile, free) plus server-side rate limiting.", "inferred"))
    return report("forms", url, findings, {"forms": len(page.forms), "fields": len(page.inputs), "methods": [f["method"] for f in page.forms]},
                  ["Error recovery and success states need a submission with approved test data and destination: NOT VERIFIED. MOS never sends real emails, bookings or charges."],
                  not_verified=("error_recovery", "success_state"), meta={"pages_sampled": 1})


# ---------------------------------------------------------------- analytics
TAG_IDS = re.compile(r"\b(G-[A-Z0-9]{6,12}|UA-\d{4,10}-\d{1,4}|GTM-[A-Z0-9]{4,8}|AW-\d{6,12})\b")


def check_analytics(url):
    resp, page = get_page(url)
    if not page:
        return unreachable_report("analytics", url, resp)
    body = resp["body"]
    lowered = body.lower()
    findings, na = [], []
    ids = Counter(TAG_IDS.findall(body))
    loaders = Counter()
    for s in page.scripts:
        for domain, name in TRACKERS.items():
            if domain in s["src"]:
                loaders[name] += 1
    pixel = re.findall(r"fbq\(\s*['\"]init['\"]\s*,\s*['\"](\d{6,20})", body)
    tools = sorted(set(loaders) | {name for domain, name in TRACKERS.items() if domain in lowered})
    if not tools and not ids:
        findings.append(finding("no-analytics", "low", "No analytics detected", resp["final_url"], "Optional: add privacy-friendly analytics (e.g. Vercel Web Analytics or Plausible) to measure results.", "inferred"))
        na += ["no_duplicates", "consent_handling", "conversion_events"]
    duplicate = [k for k, n in loaders.items() if n > 1] + [i for i, n in ids.items() if n > 2]
    if "Google Tag Manager" in loaders and any(i.startswith("G-") for i in ids) and re.search(r"gtag\(\s*['\"]config['\"]", body):
        duplicate.append("GA4 configured directly and via Tag Manager")
    if duplicate:
        findings.append(finding("duplicate-tag", "medium", "Analytics may load twice", ", ".join(duplicate[:4]), "Load each tag once; double counting inflates visits and conversions."))
    consent_mode = bool(re.search(r"gtag\(\s*['\"]consent['\"]\s*,\s*['\"]default['\"]", body))
    consent_tool = any(k in lowered for k in CONSENT_TOOLS)
    if tools and not (consent_mode or consent_tool):
        findings.append(finding("analytics-consent", "medium", "Analytics runs without consent handling", ", ".join(tools), "Add a consent banner or Google Consent Mode defaults before tags load."))
    return report("analytics", url, findings, {"tools": tools, "tag_ids": sorted(ids), "meta_pixel_ids": pixel[:3], "consent_mode": consent_mode, "consent_tool": consent_tool},
                  ["Conversion events need authorised test access (e.g. GA4 DebugView): NOT VERIFIED. No personal or patient data is read."],
                  not_verified=() if "conversion_events" in na else ("conversion_events",), na=na, meta={"pages_sampled": 1})


# ---------------------------------------------------------------- social preview
def image_size(data):
    """(width, height) from PNG, GIF, JPEG or WebP header bytes, or None."""
    try:
        if data[:8] == b"\x89PNG\r\n\x1a\n":
            return struct.unpack(">II", data[16:24])
        if data[:6] in (b"GIF87a", b"GIF89a"):
            return struct.unpack("<HH", data[6:10])
        if data[:4] == b"RIFF" and data[8:12] == b"WEBP":
            if data[12:16] == b"VP8X":
                return 1 + int.from_bytes(data[24:27], "little"), 1 + int.from_bytes(data[27:30], "little")
            if data[12:16] == b"VP8 ":
                w, h = struct.unpack("<HH", data[26:30])
                return w & 0x3FFF, h & 0x3FFF
            if data[12:16] == b"VP8L":
                b = data[21:25]
                return 1 + (((b[1] & 0x3F) << 8) | b[0]), 1 + (((b[3] & 0xF) << 10) | (b[2] << 2) | ((b[1] & 0xC0) >> 6))
        if data[:2] == b"\xff\xd8":
            i = 2
            while i < len(data) - 9:
                if data[i] != 0xFF:
                    i += 1
                    continue
                marker, length = data[i + 1], struct.unpack(">H", data[i + 2:i + 4])[0]
                if marker in (0xC0, 0xC1, 0xC2, 0xC3, 0xC5, 0xC6, 0xC7, 0xC9, 0xCA, 0xCB, 0xCD, 0xCE, 0xCF):
                    h, w = struct.unpack(">HH", data[i + 5:i + 9])
                    return w, h
                i += 2 + length
    except (struct.error, IndexError):
        return None
    return None


def check_social(url):
    resp, page = get_page(url)
    if not page:
        return unreachable_report("social", url, resp)
    m, findings, na, size = page.meta, [], [], None
    title = m.get("og:title") or m.get("twitter:title") or page.title
    if not m.get("og:title"):
        findings.append(finding("og-title", "medium", "No og:title", resp["final_url"], "Add og:title (shares otherwise fall back to the page title)."))
    if not m.get("og:description"):
        findings.append(finding("og-description", "low", "No og:description", resp["final_url"], "Add a one-sentence og:description."))
    image = m.get("og:image") or m.get("twitter:image")
    if not image:
        findings.append(finding("og-image", "high", "No share image (og:image)", resp["final_url"], "Add a 1200x630 og:image."))
        na += ["og_image_reachable", "og_image_size"]
    else:
        image = urljoin(resp["final_url"], image)
        r = fetch(image, "GET", limit=262144)
        if r["status"] != 200 or not r["headers"].get("content-type", "").startswith("image/"):
            findings.append(finding("og-image-unreachable", "high", "Share image does not load as an image",
                                    "%s (status %s, %s)" % (image, r["status"], r["headers"].get("content-type")), "Use a public, absolute https URL to a PNG/JPEG/WebP."))
            na.append("og_image_size")
        else:
            size = image_size(r.get("raw", b""))
            if size is None:
                findings.append(finding("og-image-size", "info", "Share image size could not be read", image, "Check it is 1200x630."))
            elif size[0] < 600 or size[1] < 315:
                findings.append(finding("og-image-size", "medium", "Share image is small (%dx%d)" % size, image, "Use at least 1200x630 for sharp previews."))
            elif abs(size[0] / size[1] - 1.91) > 0.35:
                findings.append(finding("og-image-size", "low", "Share image ratio %dx%d will be cropped" % size, image, "Use a 1.91:1 image (1200x630)."))
    if not m.get("og:url"):
        findings.append(finding("og-url", "low", "No og:url", resp["final_url"], "Add og:url with the canonical URL."))
    if not m.get("twitter:card"):
        findings.append(finding("twitter-card", "low", "No twitter:card", resp["final_url"], "Add <meta name=\"twitter:card\" content=\"summary_large_image\">."))
    if title and len(title) > 70:
        findings.append(finding("share-title-length", "low", "Share title %d characters (may be cut)" % len(title), title[:90], "Keep share titles under 60-70 characters."))
    preview = {"domain": urlparse(resp["final_url"]).hostname, "title": (title or "")[:70],
               "description": (m.get("og:description") or m.get("description") or "")[:160], "image": image, "image_size": size}
    return report("social", url, findings, {"preview": preview},
                  ["Platform caches (Facebook, LinkedIn, X) and final rendering need their own debug tools: NOT VERIFIED."], na=na, meta={"pages_sampled": 1})


# ---------------------------------------------------------------- launch score
def check_launch(url, max_pages, expanded=False):
    runners = {"seo": lambda: check_seo(url, max_pages), "geo": lambda: check_geo(url), "speed": lambda: check_speed(url),
               "a11y": lambda: check_a11y(url), "headers": lambda: check_headers(url)}
    extra = {"indexing": lambda: check_indexing(url, max_pages), "links": lambda: check_links(url, max_pages), "privacy": lambda: check_privacy(url),
             "conversion": lambda: check_conversion(url), "social": lambda: check_social(url), "schema": lambda: check_schema(url),
             "content-trust": lambda: check_content_trust(url), "forms": lambda: check_forms(url), "analytics": lambda: check_analytics(url)}
    areas, findings, specialist = {}, [], {}
    for name, run in runners.items():
        result = run()
        areas[name] = {"score": result["score"], "coverage": result["coverage"], "weight": LAUNCH_WEIGHTS[name], "blockers": result["blockers"]}
        findings += [dict(f, area=name) for f in result["findings"] if f["severity"] in ("high", "medium")]
    if expanded:
        for name, run in extra.items():
            result = run()
            specialist[name] = {"score": result["score"], "coverage": result["coverage"], "blockers": result["blockers"]}
            findings += [dict(f, area=name) for f in result["findings"] if f["severity"] == "high"]
    complete = all(a["score"] is not None and (a["coverage"] or 0) >= 80 for a in areas.values())
    total = round(sum(a["score"] * a["weight"] for a in areas.values()) / 100) if complete else None
    seen, top = set(), []
    for f in sorted(findings, key=lambda f: (not f["launch_blocker"], f["severity"] != "high", -LAUNCH_WEIGHTS.get(f["area"], 0))):
        if f["title"] not in seen:
            seen.add(f["title"])
            top.append(f)
    return {"tool": "mos-siteaudit", "version": VERSION, "rubric_version": RUBRIC_VERSION, "check": "launch", "target": url,
            "checked_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "score": total,
            "score_status": "PROVISIONAL" if complete else "NOT VERIFIED",
            "areas": areas, "specialist": specialist,
            "blockers": [b for a in areas.values() for b in a["blockers"]] + [b for a in specialist.values() for b in a["blockers"]],
            "top_10": [{"area": f["area"], "severity": f["severity"], "title": f["title"], "evidence": f["evidence"][:200], "fix": f["fix"], "kind": f["kind"]} for f in top[:10]],
            "meta": {"weights": LAUNCH_WEIGHTS, "crawl_limit": max_pages, "expanded": expanded, "user_agent": UA},
            "notes": ["Total = weighted category scores (technical SEO 30, AI search 15, speed 20, accessibility 20, security 15), shown only when every category has at least 80% evidence coverage; otherwise NOT VERIFIED.",
                      "Launch blockers are listed beside the score whatever the total."]}


def rubric_doc():
    return {"rubric_version": RUBRIC_VERSION, "launch_weights": LAUNCH_WEIGHTS,
            "formula": {"score": "100 x passed weight / verified weight", "coverage": "verified weight / applicable weight",
                        "statuses": "PASS, FAIL, NOT VERIFIED (never counted as a pass), N/A (excluded)",
                        "launch_total": "shown only when every core category has coverage >= 80%"},
            "checks": {c: {i: {"weight": w, "launch_blocker": b} for i, (w, _p, b) in items.items()} for c, items in RUBRIC.items()}}


# ---------------------------------------------------------------- main
CHECKS = ("page", "seo", "geo", "schema", "local", "keywords", "links", "headers", "privacy", "email", "speed", "a11y", "pwa",
          "conversion", "indexing", "hreflang", "content-trust", "forms", "analytics", "social", "launch", "rubric")


def main(argv=None):
    global ALLOW_PRIVATE
    parser = argparse.ArgumentParser(description="MOS read-only website audit")
    parser.add_argument("check", choices=CHECKS)
    parser.add_argument("target", nargs="?", default="")
    parser.add_argument("--max-pages", type=int, default=25)
    parser.add_argument("--probe-exposed", action="store_true", help="headers: also look for public .env/.git files (own site only)")
    parser.add_argument("--dkim-selector", default=None, help="email: the DKIM selector from the mail provider")
    parser.add_argument("--expanded", action="store_true", help="launch: also run the specialist checks")
    parser.add_argument("--allow-private", action="store_true", help="allow private/local addresses (the user's own dev server only)")
    args = parser.parse_args(argv)
    ALLOW_PRIVATE = args.allow_private
    pages = max(1, min(args.max_pages, 200))
    if args.check == "rubric":
        result = rubric_doc()
    elif not args.target:
        raise SystemExit(json.dumps({"error": "a URL or domain is required"}))
    elif args.check == "email":
        result = check_email(args.target, args.dkim_selector)
    else:
        url = normalise(args.target)
        result = {"page": lambda: check_page(url), "seo": lambda: check_seo(url, pages), "geo": lambda: check_geo(url),
                  "schema": lambda: check_schema(url), "local": lambda: check_local(url, pages), "keywords": lambda: check_keywords(url, pages),
                  "links": lambda: check_links(url, pages), "headers": lambda: check_headers(url, args.probe_exposed),
                  "privacy": lambda: check_privacy(url), "speed": lambda: check_speed(url), "a11y": lambda: check_a11y(url),
                  "pwa": lambda: check_pwa(url), "conversion": lambda: check_conversion(url), "indexing": lambda: check_indexing(url, pages),
                  "hreflang": lambda: check_hreflang(url, pages), "content-trust": lambda: check_content_trust(url),
                  "forms": lambda: check_forms(url), "analytics": lambda: check_analytics(url), "social": lambda: check_social(url),
                  "launch": lambda: check_launch(url, pages, args.expanded)}[args.check]()
    print(json.dumps(result, indent=1, ensure_ascii=False, default=str))
    return 0


if __name__ == "__main__":
    sys.exit(main())
