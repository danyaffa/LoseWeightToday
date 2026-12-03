#!/usr/bin/env node
// MOS real-browser website checks (read-only). Needs Playwright with Chromium on this computer.
//   node browser-check.js a11y     <url>   WCAG 2.2 A/AA scan (axe-core 4.10.2, integrity-pinned) at 1280px, 768px tablet, 375px phone
//   node browser-check.js mobile   <url>   iPhone 13, Pixel 7, 375px, iPad Mini, 1280px: overflow, tap targets, tiny text, JS errors, screenshots
//   node browser-check.js speed    <url>   lab LCP, CLS, TBT (approx.), transfer size in throttled mobile Chromium
//   node browser-check.js baseline <url>   save a regression baseline of up to 5 public routes (screenshots + page facts)
//   node browser-check.js compare  <url>   compare those routes now against the saved baseline
// Options: --allow-private (only for the user's own local dev server)
// Prints one JSON report. Screenshots go to a temp folder; baselines to ~/.mos/baselines/<host>/ (never the project).
// It never clicks, types, submits forms or logs in; private/internal network addresses are refused (SSRF protection).
"use strict";
const dns = require("dns").promises;
const fs = require("fs");
const net = require("net");
const os = require("os");
const path = require("path");

const VERSION = "2.0.0";
const AXE_URL = "https://cdnjs.cloudflare.com/ajax/libs/axe-core/4.10.2/axe.min.js";
// Subresource Integrity: the browser refuses the file unless it is byte-identical to axe-core 4.10.2
// (hash verified against both cdnjs and jsDelivr copies).
const AXE_SRI = "sha384-3NYxCdpLKVHfNs2FHPtg3qqaYuhq85m4mMnlHBlN0JzSpKYKct2PMGYfsKGaKIj4";
const PRIVATE_ROUTE = /(account|login|signin|sign-in|admin|dashboard|portal|checkout|cart|profile|settings|patient|billing)/i;

function out(obj, code = 0) { process.stdout.write(JSON.stringify(obj, null, 1) + "\n"); process.exit(code); }
function finding(id, severity, title, evidence, fix, kind = "observed") { return { id, severity, title, evidence, fix, kind }; }
// Published formula: score = 100 x PASS / (PASS + FAIL); NOT VERIFIED never counts as a pass.
function report(check, url, items, findings, facts, notes = []) {
  const order = ["high", "medium", "low", "info"];
  findings.sort((a, b) => order.indexOf(a.severity) - order.indexOf(b.severity));
  const values = Object.values(items);
  const pass = values.filter(v => v === "PASS").length, fail = values.filter(v => v === "FAIL").length;
  return { tool: "mos-browser-check", version: VERSION, check, target: url, checked_at: new Date().toISOString(),
           score: pass + fail ? Math.round(100 * pass / (pass + fail)) : null,
           coverage: values.length ? Math.round(100 * (pass + fail) / values.length) : null, items, findings, facts,
           meta: { playwright: require("playwright/package.json").version, chromium: browserVersion, environment: "headless Chromium on this computer" },
           notes: notes.concat(["Score = 100 x PASS / (PASS + FAIL); emulation is not a real device."]) };
}

let chromium, devices, browserVersion = null;
try { ({ chromium, devices } = require("playwright")); }
catch (_) {
  out({ tool: "mos-browser-check", error: "playwright_missing",
        fix: "Playwright is not installed. With the user's approval run: npm install -g playwright && npx playwright install chromium. Otherwise use the static checks in siteaudit.py." }, 3);
}

const args = process.argv.slice(2);
const allowPrivate = args.includes("--allow-private");
const [mode, url] = args.filter(a => a !== "--allow-private");
if (!["a11y", "mobile", "speed", "baseline", "compare"].includes(mode) || !/^https?:\/\/[A-Za-z0-9.-]+(:\d+)?(\/[A-Za-z0-9._~%/+-]*)?$/.test(url || "")) {
  out({ error: "usage: node browser-check.js a11y|mobile|speed|baseline|compare https://site.example/path [--allow-private]" }, 2);
}

// ---------------------------------------------------------------- SSRF protection
const hostCache = new Map();
function privateIp(ip) {
  if (net.isIPv4(ip)) {
    const [a, b] = ip.split(".").map(Number);
    return a === 10 || a === 127 || a === 0 || (a === 169 && b === 254) || (a === 172 && b >= 16 && b <= 31) || (a === 192 && b === 168)
      || (a === 100 && b >= 64 && b <= 127) || a >= 224;
  }
  const v = ip.toLowerCase();
  return v === "::1" || v === "::" || v.startsWith("fc") || v.startsWith("fd") || v.startsWith("fe80") || v.startsWith("::ffff:127.") || v.startsWith("::ffff:10.") || v.startsWith("::ffff:192.168.");
}
async function hostAllowed(host) {
  if (allowPrivate) return true;
  host = host.replace(/^\[|\]$/g, "").toLowerCase();
  if (!host || host === "localhost" || /\.(localhost|local|internal|lan|home\.arpa)$/.test(host)) return false;
  if (hostCache.has(host)) return hostCache.get(host);
  let ok;
  if (net.isIP(host)) ok = !privateIp(host);
  else {
    try { const addrs = await dns.lookup(host, { all: true }); ok = addrs.length > 0 && addrs.every(a => !privateIp(a.address)); }
    catch (_) { ok = Boolean(process.env.HTTPS_PROXY || process.env.https_proxy); }   // a proxy resolves names; it cannot reach this machine's network
  }
  hostCache.set(host, ok);
  return ok;
}
async function guard(context) {
  // Every request the page makes (redirects, images, scripts) is checked before it leaves the machine.
  await context.route("**/*", async route => {
    const u = new URL(route.request().url());
    if (["data:", "blob:"].includes(u.protocol) || (await hostAllowed(u.hostname))) return route.continue();
    return route.abort("blockedbyclient");
  });
  return context;
}

async function launch() {
  let browser;
  try { browser = await chromium.launch(); }
  catch (e) {
    try { browser = await chromium.launch({ executablePath: "/opt/pw-browsers/chromium", args: ["--headless", "--no-sandbox"] }); }
    catch (_) { out({ tool: "mos-browser-check", error: "chromium_missing", detail: String(e.message).slice(0, 200), fix: "Run: npx playwright install chromium" }, 3); }
  }
  browserVersion = browser.version();
  return browser;
}
async function open(browser, device, target = url) {
  const context = await guard(await browser.newContext({ ...device, bypassCSP: true }));
  const page = await context.newPage();
  const errors = [];
  page.on("pageerror", e => errors.push(String(e.message).slice(0, 160)));
  const response = await page.goto(target, { waitUntil: "load", timeout: 60000 });
  await page.waitForTimeout(800);
  return { context, page, errors, status: response ? response.status() : null };
}
async function loadAxe(page) {
  await page.evaluate(([src, integrity]) => new Promise((resolve, reject) => {
    const s = document.createElement("script");
    s.src = src; s.integrity = integrity; s.crossOrigin = "anonymous";
    s.onload = resolve; s.onerror = () => reject(new Error("axe-core failed to load or failed its integrity check"));
    document.head.appendChild(s);
  }), [AXE_URL, AXE_SRI]);
}
const VIEWS = {
  desktop: { viewport: { width: 1280, height: 900 } },
  tablet: () => devices["iPad Mini"],
  phone: () => devices["iPhone 13"],
};
function view(name) { const v = VIEWS[name]; return typeof v === "function" ? v() : v; }

// ---------------------------------------------------------------- a11y
async function a11y(browser) {
  const sev = { critical: "high", serious: "high", moderate: "medium", minor: "low" };
  const findings = [], items = {}, facts = {};
  const seen = new Map();
  for (const name of ["desktop", "tablet", "phone"]) {
    const { context, page } = await open(browser, view(name));
    await loadAxe(page);
    const r = await page.evaluate(async () => await window.axe.run(document, { runOnly: { type: "tag", values: ["wcag2a", "wcag2aa", "wcag21a", "wcag21aa", "wcag22aa"] } }));
    facts[name] = { passes: r.passes.length, violations: r.violations.length, incomplete: r.incomplete.length };
    for (const p of r.passes) if (!(p.id in items)) items[p.id] = "PASS";
    for (const v of r.violations) {
      items[v.id] = "FAIL";
      if (seen.has(v.id)) { seen.get(v.id).evidence += ` | also at ${name}`; continue; }
      const f = finding(v.id, sev[v.impact] || "low", `${v.help} (${v.nodes.length} element${v.nodes.length > 1 ? "s" : ""}, ${name})`,
        v.nodes.slice(0, 3).map(n => n.target.join(" ")).join(" | ").slice(0, 400), `${v.description} See ${v.helpUrl}`);
      seen.set(v.id, f); findings.push(f);
    }
    for (const i of r.incomplete) if (!(i.id in items)) items[i.id] = "NOT VERIFIED";
    await context.close();
  }
  return report("a11y-browser", url, items, findings, Object.assign({ axe: "4.10.2", widths: [1280, 768, 375] }, facts),
    ["axe finds part of WCAG automatically; keyboard-only and screen-reader checks by a person stay NOT VERIFIED. Not a compliance certificate."]);
}

// ---------------------------------------------------------------- mobile / responsive
async function mobile(browser) {
  const dir = fs.mkdtempSync(path.join(os.tmpdir(), "mos-mobile-"));
  const findings = [], items = {}, facts = {}, shots = [];
  const targets = [["iPhone 13", devices["iPhone 13"]], ["Pixel 7", devices["Pixel 7"]],
                   ["375px", { viewport: { width: 375, height: 812 }, isMobile: true, hasTouch: true, deviceScaleFactor: 2 }],
                   ["iPad Mini", devices["iPad Mini"]], ["1280px desktop", { viewport: { width: 1280, height: 900 } }]];
  for (const [name, device] of targets) {
    const { context, page, errors } = await open(browser, device);
    const m = await page.evaluate(() => {
      const w = document.documentElement.clientWidth;
      const wide = [...document.querySelectorAll("body *")].filter(el => { const r = el.getBoundingClientRect(); return r.width > 0 && r.right > w + 2; })
        .slice(0, 5).map(el => el.tagName.toLowerCase() + (el.id ? "#" + el.id : "") + (el.className && typeof el.className === "string" ? "." + el.className.split(" ")[0] : ""));
      const small = [...document.querySelectorAll("a, button, input, select, [role=button]")].filter(el => {
        const r = el.getBoundingClientRect(); if (!(r.width > 0 && r.height > 0)) return false;
        const inline = el.tagName === "A" && getComputedStyle(el).display === "inline" && el.parentElement && /^(P|LI|SPAN|TD)$/.test(el.parentElement.tagName);
        return !inline && (r.width < 24 || r.height < 24); }).length;   // WCAG 2.5.8 exempts links inside sentences
      const tiny = [...document.querySelectorAll("p, li, a, span")].filter(el => el.innerText && parseFloat(getComputedStyle(el).fontSize) < 12).length;
      return { scrollWidth: document.documentElement.scrollWidth, width: w, wide, smallTargets: small, tinyText: tiny };
    });
    const file = path.join(dir, name.replace(/\W+/g, "-") + ".png");
    await page.screenshot({ path: file, fullPage: true });
    shots.push(file);
    facts[name] = Object.assign({}, m, { consoleErrors: errors.length });
    const phone = !name.includes("desktop") && !name.includes("iPad");
    items[`no-sideways-scroll (${name})`] = m.scrollWidth > m.width + 2 ? "FAIL" : "PASS";
    if (m.scrollWidth > m.width + 2) findings.push(finding("overflow", "high", `Page scrolls sideways on ${name} (${m.scrollWidth}px > ${m.width}px)`, m.wide.join(", "), "Constrain the wide elements (max-width:100%, flex-wrap, overflow-wrap)."));
    if (phone) {
      items[`tap-targets (${name})`] = m.smallTargets > 3 ? "FAIL" : "PASS";
      if (m.smallTargets > 3) findings.push(finding("tap-targets", "medium", `${m.smallTargets} tap targets under 24px on ${name} (WCAG 2.5.8)`, name, "Make buttons and stand-alone links at least 24x24px (44px is better)."));
      items[`readable-text (${name})`] = m.tinyText > 5 ? "FAIL" : "PASS";
      if (m.tinyText > 5) findings.push(finding("tiny-text", "low", `${m.tinyText} text elements under 12px on ${name}`, name, "Use at least 16px body text on phones."));
    }
    items[`no-js-errors (${name})`] = errors.length ? "FAIL" : "PASS";
    if (errors.length) findings.push(finding("js-errors", "medium", `${errors.length} JavaScript errors on ${name}`, errors[0], "Fix the script errors."));
    await context.close();
  }
  return report("mobile", url, items, mergeById(findings), Object.assign(facts, { screenshots: shots }),
    ["Headless Chromium emulation of phone, tablet and desktop sizes; real iPhone (Safari) and Android (Chrome) testing stays NOT VERIFIED."]);
}
function mergeById(findings) {
  const by = new Map();
  for (const f of findings) { if (by.has(f.id)) by.get(f.id).title += " · also " + f.title.split(" on ").pop(); else by.set(f.id, f); }
  return [...by.values()];
}

// ---------------------------------------------------------------- speed (lab)
async function speed(browser) {
  const context = await guard(await browser.newContext({ ...devices["Pixel 7"] }));
  const page = await context.newPage();
  const cdp = await context.newCDPSession(page);
  await cdp.send("Network.enable");
  await cdp.send("Network.emulateNetworkConditions", { offline: false, latency: 150, downloadThroughput: 1.6 * 1024 * 1024 / 8, uploadThroughput: 750 * 1024 / 8 });
  await cdp.send("Emulation.setCPUThrottlingRate", { rate: 4 });
  let bytes = 0, requests = 0;
  cdp.on("Network.loadingFinished", e => { bytes += e.encodedDataLength || 0; requests += 1; });
  await page.addInitScript(() => {
    window.__mos = { lcp: 0, cls: 0, tbt: 0 };
    new PerformanceObserver(l => { for (const e of l.getEntries()) window.__mos.lcp = e.startTime; }).observe({ type: "largest-contentful-paint", buffered: true });
    new PerformanceObserver(l => { for (const e of l.getEntries()) if (!e.hadRecentInput) window.__mos.cls += e.value; }).observe({ type: "layout-shift", buffered: true });
    new PerformanceObserver(l => { for (const e of l.getEntries()) window.__mos.tbt += Math.max(0, e.duration - 50); }).observe({ type: "longtask", buffered: true });
  });
  const started = Date.now();
  await page.goto(url, { waitUntil: "load", timeout: 90000 });
  await page.waitForTimeout(3000);
  const m = await page.evaluate(() => ({ ...window.__mos, fcp: (performance.getEntriesByName("first-contentful-paint")[0] || {}).startTime || 0,
                                         ttfb: performance.getEntriesByType("navigation")[0].responseStart }));
  const facts = { profile: "Pixel 7, 4x CPU slowdown, 1.6 Mbps / 150 ms (mobile-like)", lcp_ms: Math.round(m.lcp), cls: Number(m.cls.toFixed(3)),
                  tbt_ms_approx: Math.round(m.tbt), fcp_ms: Math.round(m.fcp), ttfb_ms: Math.round(m.ttfb), load_ms: Date.now() - started,
                  transfer_kb: Math.round(bytes / 1024), requests };
  const findings = [], items = { lcp: "PASS", cls: "PASS", tbt: "PASS", weight: "PASS" };
  if (m.lcp > 2500) { items.lcp = "FAIL"; findings.push(finding("lcp", m.lcp > 4000 ? "high" : "medium", `LCP ${Math.round(m.lcp)} ms (lab; good <= 2500)`, url, "Preload and compress the hero image, render it on the server, cut render-blocking CSS/JS.")); }
  if (m.cls > 0.1) { items.cls = "FAIL"; findings.push(finding("cls", m.cls > 0.25 ? "high" : "medium", `CLS ${m.cls.toFixed(3)} (lab; good <= 0.1)`, url, "Reserve space for images and embeds (width/height or aspect-ratio).")); }
  if (m.tbt > 200) { items.tbt = "FAIL"; findings.push(finding("tbt", m.tbt > 600 ? "high" : "medium", `Total blocking time ~${Math.round(m.tbt)} ms (lab)`, url, "Split and defer heavy JavaScript.")); }
  if (bytes > 3 * 1024 * 1024) { items.weight = "FAIL"; findings.push(finding("weight", "medium", `${Math.round(bytes / 1024)} KB transferred`, url, "Compress images and remove unused code.")); }
  await context.close();
  return report("speed-browser", url, items, findings, facts, ["Lab measurement on this computer (environment-dependent); not real-user Core Web Vitals."]);
}

// ---------------------------------------------------------------- regression baseline / compare
function baseDir() { return path.join(os.homedir(), ".mos", "baselines", new URL(url).host.replace(/[^A-Za-z0-9.-]/g, "_")); }
async function routes(browser) {
  const { context, page } = await open(browser, view("desktop"));
  const origin = new URL(url).origin;
  const links = await page.evaluate(() => [...document.querySelectorAll("a[href]")].map(a => a.href));
  await context.close();
  const picked = [url];
  for (const href of links) {
    const u = new URL(href);
    u.hash = ""; u.search = "";
    if (u.origin === origin && !PRIVATE_ROUTE.test(u.pathname) && !/\.(pdf|zip|png|jpe?g|svg|webp)$/i.test(u.pathname) && !picked.includes(u.href)) picked.push(u.href);
    if (picked.length >= 5) break;
  }
  return picked;
}
async function capture(browser, target, dir, index) {
  const result = { url: target };
  for (const name of ["desktop", "phone"]) {
    const { context, page, errors, status } = await open(browser, view(name), target);
    const file = path.join(dir, `${index}-${name}.png`);
    await page.screenshot({ path: file, fullPage: false });
    const f = await page.evaluate(() => ({ title: document.title, h1: [...document.querySelectorAll("h1")].map(h => h.innerText.trim()).slice(0, 3),
                                          words: (document.body.innerText.match(/\w+/g) || []).length, links: document.querySelectorAll("a[href]").length }));
    result[name] = Object.assign(f, { status, screenshot: file, jsErrors: errors.length });
    await context.close();
  }
  return result;
}
async function baseline(browser) {
  const dir = path.join(baseDir(), new Date().toISOString().replace(/[:.]/g, "-"));
  fs.mkdirSync(dir, { recursive: true, mode: 0o700 });
  const list = await routes(browser);
  const pages = [];
  for (let i = 0; i < list.length; i++) pages.push(await capture(browser, list[i], dir, i));
  fs.writeFileSync(path.join(dir, "baseline.json"), JSON.stringify({ url, created: new Date().toISOString(), pages }, null, 1), { mode: 0o600 });
  fs.writeFileSync(path.join(baseDir(), "latest.txt"), dir, { mode: 0o600 });
  return report("baseline", url, { saved: "PASS" }, [], { folder: dir, routes: list },
    ["Saved outside the project. Routes that look private (account, admin, checkout, patient...) are skipped. Run `compare` after changes."]);
}
async function imageDiff(browser, a, b) {
  const context = await browser.newContext();
  const page = await context.newPage();
  const result = await page.evaluate(async ([x, y]) => {
    const load = src => new Promise((ok, bad) => { const i = new Image(); i.onload = () => ok(i); i.onerror = bad; i.src = src; });
    const [i1, i2] = await Promise.all([load(x), load(y)]);
    if (i1.width !== i2.width || i1.height !== i2.height) return { sizeChanged: true, ratio: 1 };
    const c = document.createElement("canvas"); c.width = i1.width; c.height = i1.height;
    const g = c.getContext("2d");
    g.drawImage(i1, 0, 0); const d1 = g.getImageData(0, 0, c.width, c.height).data;
    g.clearRect(0, 0, c.width, c.height); g.drawImage(i2, 0, 0); const d2 = g.getImageData(0, 0, c.width, c.height).data;
    let diff = 0;
    for (let k = 0; k < d1.length; k += 4) if (Math.abs(d1[k] - d2[k]) + Math.abs(d1[k + 1] - d2[k + 1]) + Math.abs(d1[k + 2] - d2[k + 2]) > 48) diff++;
    return { sizeChanged: false, ratio: diff / (d1.length / 4) };
  }, [a, b].map(p => "data:image/png;base64," + fs.readFileSync(p).toString("base64")));
  await context.close();
  return result;
}
async function compare(browser) {
  let latest;
  try { latest = fs.readFileSync(path.join(baseDir(), "latest.txt"), "utf8").trim(); }
  catch (_) { out({ tool: "mos-browser-check", error: "no_baseline", fix: "Run `node browser-check.js baseline " + url + "` first." }, 4); }
  const base = JSON.parse(fs.readFileSync(path.join(latest, "baseline.json"), "utf8"));
  const dir = fs.mkdtempSync(path.join(os.tmpdir(), "mos-compare-"));
  const findings = [], items = {}, changes = [];
  for (let i = 0; i < base.pages.length; i++) {
    const before = base.pages[i];
    const now = await capture(browser, before.url, dir, i);
    for (const name of ["desktop", "phone"]) {
      const b = before[name], n = now[name], key = `${before.url} (${name})`;
      const diff = await imageDiff(browser, b.screenshot, n.screenshot);
      const change = { route: before.url, view: name, pixels_changed_pct: Math.round(diff.ratio * 1000) / 10, title: [b.title, n.title], status: [b.status, n.status],
                       words: [b.words, n.words], before: b.screenshot, after: n.screenshot };
      changes.push(change);
      let ok = true;
      if (n.status !== b.status) { ok = false; findings.push(finding("status-changed", "high", `Status ${b.status} -> ${n.status}`, key, "Restore the page or add a redirect.")); }
      if (n.title !== b.title || JSON.stringify(n.h1) !== JSON.stringify(b.h1)) { ok = false; findings.push(finding("content-changed", "medium", "Title or H1 changed", `${key}: ${JSON.stringify([b.title, n.title])}`, "Confirm the change is intended.", "inferred")); }
      if (b.words && Math.abs(n.words - b.words) / b.words > 0.3) { ok = false; findings.push(finding("text-volume", "medium", `Text volume changed ${b.words} -> ${n.words} words`, key, "Check for missing or duplicated sections.", "inferred")); }
      if (diff.ratio > 0.02) { ok = false; findings.push(finding("visual-change", diff.ratio > 0.15 ? "high" : "medium", `${change.pixels_changed_pct}% of the screen changed`, key, "Compare the before/after screenshots and confirm the change is intended.", "inferred")); }
      if (n.jsErrors > b.jsErrors) { ok = false; findings.push(finding("new-js-errors", "high", `${n.jsErrors - b.jsErrors} new JavaScript errors`, key, "Fix the new script errors.")); }
      items[key] = ok ? "PASS" : "FAIL";
    }
  }
  return report("regression", url, items, findings, { baseline: latest, baseline_created: base.created, changes },
    ["Differences are not always regressions: explain expected changes (new content, dates, rotating images) before acting."]);
}

(async () => {
  try { if (!(await hostAllowed(new URL(url).hostname))) out({ tool: "mos-browser-check", error: "private_address_refused", fix: "Use --allow-private only for your own local dev server." }, 2); }
  catch (e) { out({ tool: "mos-browser-check", error: "invalid_url", detail: String(e.message) }, 2); }
  const browser = await launch();
  try { out(await ({ a11y, mobile, speed, baseline, compare }[mode])(browser)); }
  catch (e) { out({ tool: "mos-browser-check", check: mode, target: url, error: "check_failed", detail: String(e.message).slice(0, 300) }, 1); }
  finally { await browser.close().catch(() => {}); }
})();
