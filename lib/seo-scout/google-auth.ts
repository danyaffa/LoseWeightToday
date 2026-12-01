import crypto from 'crypto';
import { safeFetchText } from './security';

interface ServiceAccountKey {
  client_email: string;
  private_key: string;
  token_uri?: string;
}

const tokenCache = new Map<string, { accessToken: string; expiresAt: number }>();

function base64UrlEncode(input: Buffer | string): string {
  return Buffer.from(input)
    .toString('base64')
    .replace(/=/g, '')
    .replace(/\+/g, '-')
    .replace(/\//g, '_');
}

export async function getGoogleAccessToken(
  credentialsJson: string,
  scopes: string[]
): Promise<string> {
  const parsed = JSON.parse(credentialsJson) as ServiceAccountKey;
  if (!parsed.client_email || !parsed.private_key) {
    throw new Error('INVALID_GOOGLE_SERVICE_ACCOUNT');
  }

  const cacheKey = `${parsed.client_email}:${scopes.join(',')}`;
  const cached = tokenCache.get(cacheKey);
  if (cached && cached.expiresAt > Date.now() + 60_000) {
    return cached.accessToken;
  }

  const nowSec = Math.floor(Date.now() / 1000);
  const header = base64UrlEncode(JSON.stringify({ alg: 'RS256', typ: 'JWT' }));
  const payload = base64UrlEncode(
    JSON.stringify({
      iss: parsed.client_email,
      scope: scopes.join(' '),
      aud: parsed.token_uri || 'https://oauth2.googleapis.com/token',
      iat: nowSec,
      exp: nowSec + 3600,
    })
  );

  const unsignedJwt = `${header}.${payload}`;
  const signer = crypto.createSign('RSA-SHA256');
  signer.update(unsignedJwt);
  const signature = base64UrlEncode(signer.sign(parsed.private_key));
  const assertion = `${unsignedJwt}.${signature}`;

  const res = await safeFetchText('https://oauth2.googleapis.com/token', {
    method: 'POST',
    headers: { 'Content-Type': 'application/x-www-form-urlencoded' },
    body: new URLSearchParams({
      grant_type: 'urn:ietf:params:oauth:grant-type:jwt-bearer',
      assertion,
    }).toString(),
    timeoutMs: 8000,
  });

  if (res.status !== 200) {
    throw new Error(`GOOGLE_OAUTH_FAILED:${res.status}`);
  }

  const tokenData = JSON.parse(res.body) as { access_token: string; expires_in: number };
  tokenCache.set(cacheKey, {
    accessToken: tokenData.access_token,
    expiresAt: Date.now() + (tokenData.expires_in || 3600) * 1000,
  });

  return tokenData.access_token;
}
