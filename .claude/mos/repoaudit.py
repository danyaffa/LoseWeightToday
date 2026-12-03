#!/usr/bin/env python3
"""MOS repository checks (read-only): dependency review and exact-commit deployment check.

Usage:
  python3 repoaudit.py deps   <repo-path>                 dependencies, known vulnerabilities (OSV.dev), licences, updates
  python3 repoaudit.py deploy <repo-path> [--url URL]     exact Git commit -> its Vercel status on GitHub -> live smoke check
Standard library only. Reads files and runs read-only git commands; never installs, writes or pushes.
Network: api.osv.dev, registry.npmjs.org, pypi.org (deps); api.github.com and the given URL (deploy).
Optional GITHUB_TOKEN (read-only) for private repositories' commit statuses; it is only sent to api.github.com.
"""
from __future__ import annotations

import argparse
from collections import Counter
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import time
from urllib.error import HTTPError, URLError
from urllib.parse import quote
from urllib.request import Request, build_opener

sys.path.insert(0, str(Path(__file__).resolve().parent))      # sibling engine, also under python3 -I
import siteaudit  # noqa: E402

VERSION = "1.0.0"
RUBRIC_VERSION = siteaudit.RUBRIC_VERSION
UA = "MOS-RepoAudit/1.0 (+https://www.masterofallskills.com)"
COPYLEFT = re.compile(r"\b(A?GPL|LGPL|SSPL|EUPL|OSL|CC-BY-SA)", re.I)
RUBRIC = {
    "deps": {"lockfile": (6, ("no-lockfile",), False), "critical_vulnerabilities": (15, ("vuln-critical",), True),
             "high_vulnerabilities": (10, ("vuln-high",), False), "other_vulnerabilities": (4, ("vuln-other",), False),
             "major_updates": (3, ("outdated-major",), False), "licences": (4, ("licence",), False),
             "exposure_assessed": (6, ("exposure",), False)},
    "deploy": {"commit_pushed": (8, ("not-pushed",), True), "deployment_status": (15, ("deploy-",), True),
               "live_url": (10, ("smoke-",), True), "live_commit": (5, ("live-commit",), False)},
}
siteaudit.RUBRIC.update({"dependency-review": RUBRIC["deps"], "deployment-check": RUBRIC["deploy"]})


def http_json(url, body=None, headers=None, timeout=30):
    req = Request(url, data=json.dumps(body).encode() if body is not None else None,
                  headers=dict({"User-Agent": UA, "Accept": "application/json", "Content-Type": "application/json"}, **(headers or {})))
    with build_opener().open(req, timeout=timeout) as resp:
        return json.loads(resp.read(20_000_000))


def git(repo, *args):
    try:
        return subprocess.run(["git", "-C", str(repo), "-c", "core.fsmonitor=false", *args], capture_output=True, text=True, timeout=30).stdout.strip()
    except (OSError, subprocess.SubprocessError):
        return ""


# ---------------------------------------------------------------- dependencies
def npm_packages(repo):
    lock = repo / "package-lock.json"
    if not lock.is_file():
        return None
    data = json.loads(lock.read_text(encoding="utf-8"))
    pkgs = {}
    for key, meta in (data.get("packages") or {}).items():
        if not key.startswith("node_modules/") or not isinstance(meta, dict) or not meta.get("version"):
            continue
        name = key.split("node_modules/")[-1]
        pkgs[(name, meta["version"])] = {"dev": bool(meta.get("dev")), "license": meta.get("license") or "", "ecosystem": "npm", "name": name, "version": meta["version"]}
    if not pkgs:                                            # lockfile v1
        def walk(deps):
            for name, meta in (deps or {}).items():
                pkgs[(name, meta.get("version"))] = {"dev": bool(meta.get("dev")), "license": "", "ecosystem": "npm", "name": name, "version": meta.get("version")}
                walk(meta.get("dependencies"))
        walk(data.get("dependencies"))
    return list(pkgs.values())


def python_packages(repo):
    req = repo / "requirements.txt"
    if not req.is_file():
        return None
    out = []
    for line in req.read_text(encoding="utf-8").splitlines():
        m = re.match(r"^\s*([A-Za-z0-9_.-]+)(\[[^\]]*\])?\s*==\s*([A-Za-z0-9_.+-]+)", line)
        if m:
            out.append({"ecosystem": "PyPI", "name": m.group(1), "version": m.group(3), "dev": False, "license": ""})
    return out


def osv(packages):
    results = []
    for i in range(0, len(packages), 500):
        chunk = packages[i:i + 500]
        data = http_json("https://api.osv.dev/v1/querybatch", {"queries": [{"package": {"name": p["name"], "ecosystem": p["ecosystem"]}, "version": p["version"]} for p in chunk]}, timeout=60)
        results += data.get("results", [])
    found = []
    for pkg, res in zip(packages, results):
        for v in (res or {}).get("vulns", []) or []:
            found.append((pkg, v["id"]))
    details = {}
    for vid in sorted({v for _p, v in found})[:80]:
        try:
            details[vid] = http_json("https://api.osv.dev/v1/vulns/" + quote(vid), timeout=30)
        except (URLError, OSError, ValueError):
            details[vid] = {}
    return found, details


def severity_of(vuln):
    level = str((vuln.get("database_specific") or {}).get("severity", "")).upper()
    for aff in vuln.get("affected", []) or []:
        level = level or str((aff.get("ecosystem_specific") or {}).get("severity", "")).upper()
    if level in ("CRITICAL", "HIGH", "MODERATE", "MEDIUM", "LOW"):
        return {"MODERATE": "MEDIUM"}.get(level, level)
    return "UNKNOWN"


def fixed_version(vuln, name):
    for aff in vuln.get("affected", []) or []:
        if (aff.get("package") or {}).get("name") == name:
            for rng in aff.get("ranges", []) or []:
                for event in rng.get("events", []):
                    if "fixed" in event:
                        return event["fixed"]
    return None


def check_deps(repo):
    repo = Path(repo).resolve()
    findings, nv, na, facts, notes = [], ["exposure_assessed"], [], {}, []
    manifest = json.loads((repo / "package.json").read_text(encoding="utf-8")) if (repo / "package.json").is_file() else None
    packages = npm_packages(repo)
    py = python_packages(repo)
    if manifest is not None and packages is None:
        findings.append(siteaudit.finding("no-lockfile", "medium", "package.json without package-lock.json", str(repo),
                                          "Commit a lockfile so builds are reproducible and audits see exact versions (pnpm/yarn lockfiles: run their own audit)."))
    all_pkgs = (packages or []) + (py or [])
    if not all_pkgs:
        return siteaudit.report("dependency-review", str(repo), findings, {"ecosystems": []},
                                ["No supported lockfile (package-lock.json or pinned requirements.txt) found: vulnerabilities NOT VERIFIED."],
                                not_verified=tuple(k for k in RUBRIC["deps"] if k != "lockfile"))
    facts["packages"] = len(all_pkgs)
    facts["dev_only"] = sum(1 for p in all_pkgs if p["dev"])
    try:
        found, details = osv(all_pkgs)
    except (URLError, OSError, ValueError, HTTPError) as err:
        found, details = None, {}
        nv += ["critical_vulnerabilities", "high_vulnerabilities", "other_vulnerabilities"]
        notes.append("OSV.dev unreachable (%s): vulnerabilities NOT VERIFIED." % str(err)[:80])
    if found is not None:
        by_level = Counter()
        rows = []
        for pkg, vid in found:
            v = details.get(vid, {})
            level = severity_of(v)
            by_level[level] += 1
            rows.append({"id": vid, "package": pkg["name"], "version": pkg["version"], "severity": level, "dev_only": pkg["dev"],
                         "fixed": fixed_version(v, pkg["name"]), "summary": (v.get("summary") or "")[:160]})
        facts["vulnerabilities"] = rows[:60]
        facts["by_severity"] = dict(by_level)
        for level, fid, sev in (("CRITICAL", "vuln-critical", "high"), ("HIGH", "vuln-high", "high")):
            hits = [r for r in rows if r["severity"] == level]
            if hits:
                prod = [r for r in hits if not r["dev_only"]]
                findings.append(siteaudit.finding(fid, sev if prod else "medium", "%d %s advisories (%d in production dependencies)" % (len(hits), level.lower(), len(prod)),
                                                  "; ".join("%s@%s %s%s" % (r["package"], r["version"], r["id"], " -> fix " + r["fixed"] if r["fixed"] else "") for r in hits[:6]),
                                                  "Check whether the vulnerable code path is used, then apply the smallest fixed version; get approval for major upgrades."))
        other = [r for r in rows if r["severity"] not in ("CRITICAL", "HIGH")]
        if other:
            findings.append(siteaudit.finding("vuln-other", "low", "%d other advisories (moderate/low/unknown)" % len(other),
                                              "; ".join("%s@%s %s" % (r["package"], r["version"], r["id"]) for r in other[:6]), "Fix during routine updates."))
    licences = Counter(p["license"] for p in all_pkgs if p["license"])
    copyleft = sorted({"%s (%s)" % (p["name"], p["license"]) for p in all_pkgs if p["license"] and COPYLEFT.search(str(p["license"])) and not p["dev"]})
    if copyleft:
        findings.append(siteaudit.finding("licence-copyleft", "medium", "%d production dependencies with copyleft licences" % len(copyleft), ", ".join(copyleft[:8]),
                                          "Confirm the licence terms suit how the app is distributed (not legal advice).", "inferred"))
    if not licences:
        nv.append("licences")
    facts["licences"] = dict(licences.most_common(12))
    if manifest is not None:
        direct = {**(manifest.get("dependencies") or {}), **(manifest.get("devDependencies") or {})}
        installed = {p["name"]: p["version"] for p in packages or []}
        majors = []
        for name in list(direct)[:60]:
            if name not in installed:
                continue
            try:
                latest = http_json("https://registry.npmjs.org/%s/latest" % quote(name, safe="@"), timeout=20).get("version", "")
            except (URLError, OSError, ValueError, HTTPError):
                continue
            if latest.split(".")[0].isdigit() and installed[name].split(".")[0].isdigit() and int(latest.split(".")[0]) > int(installed[name].split(".")[0]):
                majors.append("%s %s -> %s" % (name, installed[name], latest))
        facts["major_updates"] = majors
        if majors:
            findings.append(siteaudit.finding("outdated-major", "low", "%d direct dependencies are a major version behind" % len(majors), "; ".join(majors[:8]),
                                              "Plan major upgrades separately with release notes and tests; they can break the build."))
    notes.append("Exposure (is the vulnerable function reachable in this app?) needs a code review: NOT VERIFIED until done.")
    return siteaudit.report("dependency-review", str(repo), findings, facts, notes, not_verified=nv, na=na,
                            meta={"sources": "OSV.dev (free), npm registry", "lockfiles": [n for n in ("package-lock.json", "requirements.txt") if (repo / n).is_file()]})


# ---------------------------------------------------------------- deployment
def github_repo(repo):
    remote = git(repo, "remote", "get-url", "origin")
    m = re.search(r"github\.com[:/]([A-Za-z0-9_.-]+)/([A-Za-z0-9_.-]+?)(\.git)?$", remote)
    return (m.group(1), m.group(2)) if m else (None, None)


def check_deploy(repo, live_url=None):
    repo = Path(repo).resolve()
    findings, nv, facts, notes = [], [], {}, []
    sha = git(repo, "rev-parse", "HEAD")
    if not re.fullmatch(r"[0-9a-f]{40}", sha):
        return siteaudit.report("deployment-check", str(repo), [], {}, ["Not a git repository."], not_verified=tuple(RUBRIC["deploy"]))
    branch = git(repo, "rev-parse", "--abbrev-ref", "HEAD")
    owner, name = github_repo(repo)
    facts.update(sha=sha, branch=branch, repository="%s/%s" % (owner, name) if owner else None, dirty=bool(git(repo, "status", "--porcelain")))
    remote_has = git(repo, "branch", "-r", "--contains", sha)
    if not remote_has:
        findings.append(siteaudit.finding("not-pushed", "high", "This commit is not on any remote branch", sha[:12], "Push it first; only pushed commits deploy."))
    if facts["dirty"]:
        notes.append("Uncommitted changes exist locally; they are not part of any deployment.")
    statuses = None
    if owner:
        headers = {"Authorization": "Bearer " + os.environ["GITHUB_TOKEN"]} if os.environ.get("GITHUB_TOKEN") else {}
        try:
            statuses = http_json("https://api.github.com/repos/%s/%s/commits/%s/status" % (owner, name, sha), headers=headers, timeout=30)
        except HTTPError as err:
            notes.append("GitHub status API: HTTP %s (private repository needs GITHUB_TOKEN or the GitHub connector)." % err.code)
        except (URLError, OSError, ValueError) as err:
            notes.append("GitHub status API unreachable: %s" % str(err)[:80])
    vercel = [s for s in (statuses or {}).get("statuses", []) if str(s.get("context", "")).lower().startswith("vercel")]
    if not vercel:
        nv.append("deployment_status")
        notes.append("No Vercel status found for this exact commit: deployment NOT VERIFIED (check the Vercel connector or dashboard).")
    else:
        state = vercel[0].get("state")
        facts["vercel"] = {"state": state, "description": vercel[0].get("description"), "target_url": vercel[0].get("target_url")}
        if state in ("failure", "error"):
            findings.append(siteaudit.finding("deploy-red", "high", "Vercel deployment for this commit is RED (%s)" % state, vercel[0].get("description", ""),
                                              "Open the build log, fix that failure only; no new feature work until GREEN."))
        elif state == "pending":
            nv.append("deployment_status")
            notes.append("Deployment still building: re-run in a minute.")
    if live_url:
        r = siteaudit.fetch(siteaudit.normalise(live_url))
        facts["live"] = {"url": r["final_url"], "status": r["status"], "error": r["error"], "ms": r["ms"]}
        if r["error"] or (r["status"] or 0) >= 400:
            findings.append(siteaudit.finding("smoke-failed", "high", "Live URL check failed", "%s -> %s" % (live_url, r["status"] or r["error"]), "Investigate the deployment and its logs."))
        live_shas = set(re.findall(r"\b[0-9a-f]{40}\b", r["body"] or ""))
        if sha in live_shas:
            facts["live_commit_match"] = True
        else:
            nv.append("live_commit")
            notes.append("The live site does not expose its commit SHA (e.g. a /api/health endpoint): live commit match NOT VERIFIED.")
    else:
        nv += ["live_url", "live_commit"]
    notes.append("GREEN confirms deployment status only, never security or end-to-end correctness.")
    return siteaudit.report("deployment-check", str(repo), findings, facts, notes, not_verified=nv, meta={"git": git(repo, "--version")})


def main(argv=None):
    parser = argparse.ArgumentParser(description="MOS read-only repository checks")
    parser.add_argument("check", choices=("deps", "deploy"))
    parser.add_argument("repo")
    parser.add_argument("--url", default=None)
    args = parser.parse_args(argv)
    if not Path(args.repo).is_dir():
        raise SystemExit(json.dumps({"error": "repository folder not found"}))
    result = check_deps(args.repo) if args.check == "deps" else check_deploy(args.repo, args.url)
    print(json.dumps(result, indent=1, ensure_ascii=False, default=str))
    return 0


if __name__ == "__main__":
    sys.exit(main())
