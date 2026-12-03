"""Preview isolation check against the hosting provider (Vercel).

Must pass before anything that could execute app code against real services, such
as pushing a branch that Vercel builds as a Preview deployment. Values are read
only to compare in memory; output contains key names and verdicts, never values.
"""
from __future__ import annotations
import datetime as dt
import hashlib
import json
import os
from urllib.error import HTTPError, URLError
from urllib.parse import quote, urlencode, urlparse
from urllib.request import Request, urlopen

from common import Blocked

API = "https://api.vercel.com"


def _call(path, token, team, opener):
    scope = {"teamId": team} if (team or "").startswith("team_") else ({"slug": team} if team else {})
    url = API + path + ("?" + urlencode(scope) if scope else "")
    req = Request(url, headers={"Authorization": "Bearer " + token, "Accept": "application/json",
                                "User-Agent": "mos-agent-isolation"})
    try:
        with opener(req, timeout=20) as response:
            return json.loads(response.read(4_000_001))
    except HTTPError as error:
        raise Blocked("Vercel API %s -> HTTP %d" % (path.split("/env/")[0], error.code))
    except (URLError, TimeoutError, OSError, ValueError):
        raise Blocked("Vercel API unavailable")


def _digest(v):
    return hashlib.sha256(v.encode()).hexdigest() if isinstance(v, str) else None


def evaluate(envs, value_of, rules):
    findings = {}
    # sensitive_keys: credentials (also never allowed in the agent's own environment).
    # must_differ_keys: non-secret identifiers (e.g. a Firebase project id) Preview must not share.
    sensitive = list(rules.get("sensitive_keys", [])) + list(rules.get("must_differ_keys", []))
    prefixes = rules.get("required_preview_prefix", {})
    hosts = rules.get("forbidden_preview_hosts", {})
    for key in sorted(set(sensitive) | set(prefixes) | set(hosts)):
        rows = [e for e in envs if e.get("key") == key and not e.get("gitBranch")]
        prod = [e for e in rows if "production" in (e.get("target") or [])]
        prev = [e for e in rows if "preview" in (e.get("target") or [])]
        if not prev:
            findings[key] = "ABSENT_IN_PREVIEW"
            continue
        if any(e in prod for e in prev):
            findings[key] = "NOT_ISOLATED_SHARED_RECORD"
            continue
        pv = value_of(prev[0])
        if pv is None:
            findings[key] = "NOT_VERIFIED_UNREADABLE"
            continue
        if key in hosts and (urlparse(pv).hostname or pv).lower() in {h.lower() for h in hosts[key]}:
            findings[key] = "NOT_ISOLATED_FORBIDDEN_HOST"
            continue
        if key in prefixes and not pv.startswith(prefixes[key]):
            findings[key] = "NOT_ISOLATED_WRONG_PREFIX"
            continue
        if prod:
            pr = value_of(prod[0])
            if pr is None:
                findings[key] = "NOT_VERIFIED_UNREADABLE"
                continue
            if _digest(pr) == _digest(pv):
                findings[key] = "NOT_ISOLATED_SAME_VALUE"
                continue
        findings[key] = "ISOLATED"
    values = set(findings.values())
    verdict = ("NOT_ISOLATED" if any(v.startswith("NOT_ISOLATED") for v in values)
               else "NOT_VERIFIED" if any(v.startswith("NOT_VERIFIED") for v in values) or not findings
               else "ISOLATED")
    return {"verdict": verdict, "keys": findings}


def project_from_status(statuses):
    """Team slug and project name from a Vercel commit-status link: https://vercel.com/<team>/<project>/<id>."""
    for s in statuses or []:
        parts = urlparse(s.get("target_url") or "")
        bits = [b for b in parts.path.split("/") if b]
        if parts.hostname == "vercel.com" and len(bits) >= 2:
            return bits[0], bits[1]
    return None, None


def attestation_status(rules, today=None):
    """Owner attestation recorded in .mos/config.json through a reviewed commit (no key needed)."""
    att = rules.get("owner_attestation") or {}
    try:
        on = dt.date.fromisoformat(str(att.get("verified_on", "")))
    except ValueError:
        return {"verdict": "NOT_VERIFIED", "reason": "No valid owner attestation in .mos/config.json"}
    age = ((today or dt.date.today()) - on).days
    max_age = int(rules.get("attestation_max_age_days", 90))
    if not att.get("verified_by") or age < 0 or age > max_age:
        return {"verdict": "NOT_VERIFIED", "reason": "Owner attestation missing a name or older than %d days" % max_age}
    return {"verdict": "ISOLATED", "mode": "owner_attested", "verified_by": str(att["verified_by"])[:80],
            "verified_on": on.isoformat()}


def decide(repo, rules, statuses, token=None, opener=urlopen, today=None):
    """Automatic proof when a Vercel token is available; otherwise the owner's attestation.
    An automatic NOT_ISOLATED result always blocks, even if an attestation exists."""
    token = token if token is not None else os.environ.get("VERCEL_TOKEN", "")
    if token:
        team, project = project_from_status(statuses)
        auto = check(repo, rules, token, project, team, opener) if project else \
            {"verdict": "NOT_VERIFIED", "reason": "No Vercel status link to identify the project"}
        auto["mode"] = "vercel_api"
        if auto["verdict"] != "NOT_VERIFIED":
            return auto
        att = attestation_status(rules, today)
        return att if att["verdict"] == "ISOLATED" else auto
    return attestation_status(rules, today)


def check(repo, rules, token, project, team, opener=urlopen):
    if not token or not project:
        return {"verdict": "NOT_VERIFIED", "reason": "Vercel token or project not available"}
    try:
        info = _call("/v9/projects/" + quote(project, safe=""), token, team, opener)
        link = info.get("link") or {}
        linked = "%s/%s" % (link.get("org"), link.get("repo"))
        if linked.lower() != repo.lower():
            return {"verdict": "NOT_VERIFIED", "reason": "Vercel project is not linked to this repository"}
        project = info.get("id") or project
        envs = _call("/v10/projects/%s/env" % quote(project, safe=""), token, team, opener).get("envs", [])
    except Blocked as error:
        return {"verdict": "NOT_VERIFIED", "reason": str(error)}

    def value_of(env):
        if env.get("type") == "sensitive":
            return None
        try:
            return _call("/v1/projects/%s/env/%s" % (quote(project, safe=""), quote(env["id"], safe="")),
                         token, team, opener).get("value")
        except Blocked:
            return None

    result = evaluate(envs, value_of, rules)
    result["project_linked"] = True
    return result
