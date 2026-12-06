import crypto from 'crypto';
import dns from 'dns/promises';
import net from 'net';

const STATIC_ALLOWED_HOSTS = new Set([
  'www.loseweighttoday.com.au',
  'loseweighttoday.com.au',
  'www.googleapis.com',
  'oauth2.googleapis.com',
  'searchconsole.googleapis.com',
  'analyticsdata.googleapis.com',
  'firestore.googleapis.com',
  'ssl.gstatic.com',
  'www.bing.com',
  'ssl.bing.com',
  'status.search.google.com',
  'developers.google.com',
  'blogs.bing.com',
]);

export function verifyCronSecretConstantTime(authHeader: string | null, expectedSecret: string): boolean {
  if (!authHeader || !expectedSecret || expectedSecret.length < 16) return false;
  const prefix = 'Bearer ';
  if (!authHeader.startsWith(prefix)) return false;
  const provided = authHeader.slice(prefix.length).trim();
  const a = Buffer.from(provided, 'utf8');
  const b = Buffer.from(expectedSecret, 'utf8');
  if (a.length !== b.length) return false;
  return crypto.timingSafeEqual(a, b);
}

export function isPrivateOrReservedIp(ip: string): boolean {
  if (net.isIPv4(ip)) {
    const parts = ip.split('.').map(Number);
    if (parts[0] === 10 || parts[0] === 127 || parts[0] === 0) return true;
    if (parts[0] === 169 && parts[1] === 254) return true;
    if (parts[0] === 172 && parts[1] >= 16 && parts[1] <= 31) return true;
    if (parts[0] === 192 && parts[1] === 168) return true;
    if (parts[0] >= 224 || (parts[0] === 100 && parts[1] >= 64 && parts[1] <= 127) ||
        (parts[0] === 198 && (parts[1] === 18 || parts[1] === 19)) ||
        (parts[0] === 192 && parts[1] === 0) ||
        (parts[0] === 198 && parts[1] === 51 && parts[2] === 100) ||
        (parts[0] === 203 && parts[1] === 0 && parts[2] === 113)) return true;
    return false;
  }
  if (net.isIPv6(ip)) {
    const lower = ip.toLowerCase();
    if (lower === '::1' || lower === '::' || lower.startsWith('fc') || lower.startsWith('fd') || lower.startsWith('fe80')) {
      return true;
    }
    // Accept only ordinary global unicast IPv6; reject mapped/transition and
    // special-purpose ranges rather than allowing arbitrary IPv6.
    const groups = lower.split(':');
    const first = Number.parseInt(groups[0], 16);
    if (!Number.isFinite(first) || first < 0x2000 || first > 0x3fff) return true;
    if (first === 0x2002 || first === 0x3fff) return true;
    // Teredo tunnelling is only 2001:0000::/32, not the whole 2001::/16 —
    // googleapis.com's real AAAA records (2001:4860::/32) live in that wider
    // range and were being blocked as a false positive.
    if (first === 0x2001 && Number.parseInt(groups[1] || '0', 16) === 0) return true;
    return false;
  }
  return true;
}

export async function validateOutboundUrl(
  rawUrl: string,
  extraAllowedHosts: string[] = []
): Promise<URL> {
  const parsed = new URL(rawUrl);
  if (parsed.protocol !== 'https:') {
    throw new Error(`BLOCKED_PROTOCOL:${parsed.protocol}`);
  }
  if (parsed.username || parsed.password || parsed.port) throw new Error('BLOCKED_URL_AUTHORITY');
  const host = parsed.hostname.toLowerCase();
  const allowlist = new Set([...STATIC_ALLOWED_HOSTS, ...extraAllowedHosts.map((h) => h.toLowerCase())]);
  if (!allowlist.has(host)) {
    throw new Error(`BLOCKED_HOST:${host}`);
  }

  const records = await dns.lookup(host, { all: true });
  if (!records.length) {
    throw new Error(`DNS_RESOLUTION_FAILED:${host}`);
  }
  for (const rec of records) {
    if (isPrivateOrReservedIp(rec.address)) {
      throw new Error(`BLOCKED_PRIVATE_IP:${host}`);
    }
  }
  return parsed;
}

export async function safeFetchText(
  rawUrl: string,
  options: {
    method?: 'GET' | 'POST' | 'PATCH';
    headers?: Record<string, string>;
    body?: string;
    timeoutMs?: number;
    maxBytes?: number;
    maxRedirects?: number;
    extraAllowedHosts?: string[];
  } = {}
): Promise<{ status: number; finalUrl: string; redirectChain: string[]; body: string; elapsedMs: number }> {
  const timeoutMs = options.timeoutMs ?? 8000;
  const maxBytes = options.maxBytes ?? 1_500_000;
  const maxRedirects = options.maxRedirects ?? 3;
  const redirectChain: string[] = [];
  let currentUrl = rawUrl;
  const start = Date.now();

  for (let hop = 0; hop <= maxRedirects; hop++) {
    const validated = await validateOutboundUrl(currentUrl, options.extraAllowedHosts);
    const controller = new AbortController();
    const timer = setTimeout(() => controller.abort(), timeoutMs);

    try {
      const res = await fetch(validated.toString(), {
        method: options.method || 'GET',
        headers: {
          'User-Agent': 'LoseWeightToday-SEOScout/1.1 (+https://www.loseweighttoday.com.au)',
          ...(options.headers || {}),
        },
        body: options.body,
        redirect: 'manual',
        signal: controller.signal,
      });

      if (res.status >= 300 && res.status < 400) {
        const loc = res.headers.get('location');
        if (!loc) {
          return { status: res.status, finalUrl: currentUrl, redirectChain, body: '', elapsedMs: Date.now() - start };
        }
        const next = new URL(loc, validated);
        if (next.origin !== validated.origin && (options.body || Object.keys(options.headers || {}).some(k => k.toLowerCase() === 'authorization'))) {
          throw new Error('BLOCKED_CREDENTIAL_REDIRECT');
        }
        const nextUrl = next.toString();
        redirectChain.push(`${res.status}->${nextUrl}`);
        currentUrl = nextUrl;
        continue;
      }

      const reader = res.body?.getReader();
      if (!reader) {
        return { status: res.status, finalUrl: currentUrl, redirectChain, body: '', elapsedMs: Date.now() - start };
      }

      const chunks: Uint8Array[] = [];
      let total = 0;
      while (true) {
        const { done, value } = await reader.read();
        if (done) break;
        if (value) {
          total += value.byteLength;
          if (total > maxBytes) {
            await reader.cancel();
            throw new Error(`RESPONSE_TOO_LARGE:${total}`);
          }
          chunks.push(value);
        }
      }

      const body = Buffer.concat(chunks).toString('utf8');
      return {
        status: res.status,
        finalUrl: currentUrl,
        redirectChain,
        body,
        elapsedMs: Date.now() - start,
      };
    } finally {
      clearTimeout(timer);
    }
  }

  throw new Error('TOO_MANY_REDIRECTS');
}

export function sanitizeUntrustedText(input: string, maxLen = 240): string {
  return input
    .replace(/<[^>]*>/g, ' ')
    .replace(/[\u0000-\u001F\u007F]/g, ' ')
    .replace(/\s+/g, ' ')
    .trim()
    .slice(0, maxLen);
}

export function sanitizeErrorCode(err: unknown): string {
  const msg = err instanceof Error ? err.message : String(err);
  return msg.replace(/[^A-Za-z0-9_.:-]/g, '_').slice(0, 80);
}
