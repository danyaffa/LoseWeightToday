"""Research improvements from public sources. Runs with NO credentials and NO write access.

Internet content is untrusted data: only narrowly parsed fields (package names,
version strings, severities, deprecation flags) are kept, length-limited and
character-filtered, and nothing fetched is ever executed or followed as an
instruction. Output is a list of proposals; applying any of them needs approval.
"""
from __future__ import annotations
import json
import os
from pathlib import Path
import re
import sys
from urllib.error import HTTPError, URLError
from urllib.parse import quote
from urllib.request import Request, urlopen

from common import Blocked, ROOT, load_config, run, write_result

SAFE = re.compile(r"[^A-Za-z0-9@/._+~^<>=| -]")
REGISTRY = "https://registry.npmjs.org/"


def clean(value, limit=120):
    return SAFE.sub("", str(value))[:limit]


def major(spec):
    m = re.search(r"(\d+)", spec or "")
    return int(m.group(1)) if m else None


def latest(name, opener=urlopen):
    if not re.fullmatch(r"(@[a-z0-9._-]+/)?[a-z0-9._-]+", name):
        return None
    req = Request(REGISTRY + quote(name, safe="@") + "/latest",
                  headers={"Accept": "application/json", "User-Agent": "mos-agent-research"})
    try:
        with opener(req, timeout=15) as response:
            doc = json.loads(response.read(500_001))
    except (HTTPError, URLError, TimeoutError, OSError, ValueError):
        return None
    return {"version": clean(doc.get("version", ""), 40), "deprecated": bool(doc.get("deprecated"))}


def dependency_proposals(pkg, opener=urlopen):
    deps = {**pkg.get("dependencies", {}), **pkg.get("devDependencies", {})}
    out = []
    for name, spec in sorted(deps.items())[:200]:
        info = latest(name, opener)
        if not info:
            continue
        cur, new = major(spec), major(info["version"])
        if info["deprecated"]:
            out.append({"type": "deprecated", "package": clean(name), "current": clean(spec, 40),
                        "latest": info["version"], "risk": "R2", "approval": "required"})
        elif cur is not None and new is not None and new > cur:
            out.append({"type": "major_update", "package": clean(name), "current": clean(spec, 40),
                        "latest": info["version"], "risk": "R3", "approval": "required"})
    return out


def audit_proposals():
    try:  # npm audit exits 1 when vulnerabilities exist; keep its full JSON output
        raw = run(["npm", "audit", "--package-lock-only", "--json"], capture=True, timeout=300, ok_codes=(0, 1))
    except Blocked:
        return [{"type": "audit_unavailable", "risk": "R0", "approval": "n/a"}]
    try:
        data = json.loads(raw[raw.find("{"):]) if "{" in raw else {}
    except ValueError:
        return [{"type": "audit_unavailable", "risk": "R0", "approval": "n/a"}]
    out = []
    for name, v in sorted((data.get("vulnerabilities") or {}).items())[:200]:
        sev = clean(v.get("severity", "unknown"), 12)
        out.append({"type": "vulnerability", "package": clean(name), "severity": sev,
                    "fix_available": bool(v.get("fixAvailable")),
                    "risk": "R2" if sev in ("low", "moderate") else "R3", "approval": "required"})
    return out


def main():
    if any(os.environ.get(k) for k in ("GITHUB_TOKEN", "ANTHROPIC_API_KEY", "VERCEL_TOKEN", "GH_TOKEN")):
        write_result("research", {"task": "research", "status": "BLOCKED",
                                  "reason": "Research must run without credentials"})
        return 1
    try:
        config = load_config()
        pkg_path = ROOT / "package.json"
        proposals = []
        if pkg_path.exists():
            pkg = json.loads(pkg_path.read_text(encoding="utf-8"))
            proposals += dependency_proposals(pkg)
            if (ROOT / "package-lock.json").exists():
                proposals += audit_proposals()
        watch = config.get("research", {}).get("watch_packages", [])
        for name in watch[:50]:
            info = latest(name)
            if info:
                proposals.append({"type": "connector_candidate", "package": clean(name), "latest": info["version"],
                                  "deprecated": info["deprecated"], "risk": "R3", "approval": "required"})
        write_result("research", {"task": "research", "proposals": proposals,
                                  "note": "Proposals only. Sources are untrusted; nothing was applied."})
        return 0
    except (Blocked, ValueError, OSError) as error:
        write_result("research", {"task": "research", "status": "BLOCKED", "reason": clean(error, 200)})
        return 1


if __name__ == "__main__":
    sys.exit(main())
