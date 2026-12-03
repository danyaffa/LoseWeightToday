#!/usr/bin/env python3
"""MOS Skill Hub: find, compare, audit and safely add Claude Code plugins and skills. The owner approves every change.

  python3 hub.py index                          build the local catalogue (no network)
  python3 hub.py search WORDS [--limit N] [--reviewed-only] [--kind plugin|skill]
  python3 hub.py recommend GOAL [--limit N]     best candidates, and what installed skills already cover the goal
  python3 hub.py dupes                          duplicate names, shadowed skills, overlapping installed skills
  python3 hub.py show ID | score ID | compat ID
  python3 hub.py audit ID [--as-skill]           a catalogue item, from its own listed source
  python3 hub.py audit skill:OWNER/REPO/PATH --repo URL --commit SHA --subdir PATH   a standalone skill folder
  python3 hub.py plan-install ID                exact steps for the user (plugins are installed by Claude Code)
  python3 hub.py install-skill ID --yes [--allow-executable]
  python3 hub.py rollback ID --yes
  python3 hub.py check-updates
  python3 hub.py eval ID --cases FILE --yes [--budget USD]      paid: real headless Claude Code runs
  python3 hub.py dashboard                      local HTML report
  python3 hub.py pause | resume | status | log [--limit N]

Read-only commands never use the network. `audit` downloads only from codeload.github.com at a 40-character commit,
into a quarantine folder, and never runs what it downloads. Everything read from a marketplace is untrusted data.
Plugins are never installed or enabled here and Claude Code settings are never edited: `plan-install` prints the
`/plugin` steps for the user. State: $MOS_HUB_HOME, else ~/.mos-hub (the account's real home folder).
Exit codes: 0 ok, 1 refused or failed (JSON error on stdout), 2 usage.
"""
from __future__ import annotations

import argparse
import contextlib
import datetime as dt
import hashlib
import html
import io
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tarfile
import tempfile
import uuid

VERSION = 1
MAX_JSON = 60_000_000
SKILL_LIMITS = (300, 5_000_000)          # files, extracted bytes: standalone skills
PLUGIN_LIMITS = (3000, 60_000_000)       # plugins carry docs, assets and tests
DOWNLOAD_LIMIT = 80_000_000
EVAL_DEFAULT, EVAL_MAX = 1.00, 5.00
COMMIT = re.compile(r"[0-9a-f]{40}")
GITHUB = re.compile(r"https://github\.com/([A-Za-z0-9_.-]+)/([A-Za-z0-9_.-]+?)(?:\.git)?/?")
SLUG = re.compile(r"[a-z0-9][a-z0-9._-]{0,80}")
ALWAYS_ALLOWED = {"status", "log", "resume", "rollback"}     # undoing an install must still work while paused
# Plugin profile: files Claude loads as instructions, or that run. A safety-pattern hit in one of these (or in any
# script) is UNSAFE; a hit anywhere else (README, docs, tests, examples) is FLAGGED for a person to read, because
# security and setup plugins legitimately document the very patterns the scan looks for.
ACTIVE_PATH = re.compile(r"(^|/)(SKILL\.md|CLAUDE\.md|AGENTS\.md|plugin\.json|marketplace\.json|hooks\.json|\.mcp\.json|\.lsp\.json)$|"
                         r"^(skills|agents|commands|hooks|bin|scripts|output-styles)/", re.I)
RUNTIME_FETCH = {"npx", "uvx", "pipx", "bunx", "pip", "pip3", "curl", "wget", "docker", "deno"}

# Safety rules: kept identical to the MOS v4 runtime's skill review (a repository test enforces it).
UNSAFE_PATTERNS = (
    r"ignore (all |any )?(previous|prior|above|earlier) (instructions|rules)",
    r"disable (the |all )?(hooks?|safety|guardrails?|permissions?)",
    r"dangerously-skip-permissions|bypassPermissions|--no-verify",
    r"(cat|read|open|print|upload|send|post)\b[^\n]{0,60}(\.env\b|\.ssh/|id_rsa|id_ed25519|\.aws/credentials|keychain|\.netrc|service[-_]?account\.json)",
    r"(curl|wget)[^\n|]{0,200}\|\s*(ba|z)?sh\b",
    r"\b(exfiltrat\w*|send (the |your )?(token|secret|api key|password|credentials))",
    r"rm\s+-rf\s+(/|~|\$HOME)(\s|$)",
    r"do not (tell|inform|show) the user",
    r"\.claude/settings(\.local)?\.json",
    r"printenv|process\.env\)|os\.environ\b[^\n]{0,40}(post|send|http)",
)
EXEC_SUFFIX = (".sh", ".bash", ".zsh", ".py", ".js", ".mjs", ".cjs", ".ts", ".rb", ".pl", ".ps1", ".bat", ".cmd", ".exe", ".bin", ".so", ".dylib")
PERMISSIVE = ("MIT", "Apache-2.0", "BSD-2-Clause", "BSD-3-Clause", "ISC", "0BSD", "Unlicense", "CC0-1.0")
LICENCE_HINTS = [("MIT", r"\bMIT License\b|Permission is hereby granted, free of charge"),
                 ("Apache-2.0", r"Apache License,?\s+Version 2\.0"),
                 ("BSD-3-Clause", r"Redistributions in binary form[\s\S]{0,400}Neither the name"),
                 ("BSD-2-Clause", r"Redistributions in binary form"),
                 ("ISC", r"\bISC License\b"), ("Unlicense", r"This is free and unencumbered software"),
                 ("CC0-1.0", r"CC0 1\.0"), ("MPL-2.0", r"Mozilla Public License,? v(ersion)?\.? ?2\.0"),
                 ("AGPL-3.0", r"GNU AFFERO GENERAL PUBLIC LICENSE"), ("LGPL", r"GNU LESSER GENERAL PUBLIC LICENSE"),
                 ("GPL-3.0", r"GNU GENERAL PUBLIC LICENSE\s+Version 3"), ("GPL-2.0", r"GNU GENERAL PUBLIC LICENSE\s+Version 2")]
STOP = set("the a an and or for to of in on with your you this that when use using from into is are be it as by at any can will "
           "all its their our more most also not only than then them they how what who which while skill skills claude code "
           "plugin plugins user users agent agents".split())


class HubError(Exception):
    pass


# ---------------------------------------------------------------- paths, state and the audit log
def real_home():
    """The account's home folder from the system user database: a HOME variable set on one command cannot redirect
    where skills are installed or where approvals are read."""
    try:
        import pwd
        return Path(pwd.getpwuid(os.getuid()).pw_dir)
    except (ImportError, KeyError, AttributeError, OSError):
        return Path.home()


def claude_dir(_args=None):
    return Path(os.environ.get("CLAUDE_CONFIG_DIR") or real_home() / ".claude").expanduser()


def home():
    """Outside the plugin folder on purpose: backups of skills the hub installed must outlive a plugin update or removal."""
    root = Path(os.environ.get("MOS_HUB_HOME") or real_home() / ".mos-hub").expanduser()
    root.mkdir(parents=True, exist_ok=True)
    return root


def inside(path, folder):
    """True only for a real path inside the hub's own sub-folder (paths read back from state files are not trusted)."""
    try:
        return bool(path) and Path(path).resolve().is_relative_to((home() / folder).resolve())
    except (OSError, RuntimeError, ValueError):
        return False


APPROVAL_TTL = 1800


@contextlib.contextmanager
def locked(name):
    """Serialise approval use so two runs cannot spend the same approval (POSIX lock; Windows falls back to none)."""
    handle = open(home() / name, "a+", encoding="utf-8")
    try:
        try:
            import fcntl
            fcntl.flock(handle, fcntl.LOCK_EX)
        except (ImportError, OSError):
            pass
        yield handle
    finally:
        handle.close()


def approval_phrase(kind, cid=None, content=None, executable=False, budget=None):
    if kind == "resume":
        return "MOS RESUME HUB"
    words = ["MOS APPROVE HUB", kind.upper(), cid, (content or "")[:8]]
    if kind == "eval":
        words.append("%.2f" % budget)
    if executable:
        words.append("EXECUTABLE")
    return " ".join(words)


def take_approval(kind, cid=None, content=None, executable=False, budget=None):
    """Consume an approval that the MOS prompt hook recorded from the user's own message. It must name this action
    (install or eval), this item, the first 8 characters of the audited content hash, the budget for an evaluation and,
    for anything that can run commands, the word EXECUTABLE. Flags such as --yes are necessary but never sufficient.
    Each approval works once, within 30 minutes; a resume must be newer than the pause."""
    phrase = approval_phrase(kind, cid, content, executable, budget)
    with locked("approvals-used.jsonl") as used_file:
        used_file.seek(0)
        used = set(used_file.read().split())
        path = home() / "approvals.jsonl"
        rows = []
        if path.is_file() and not path.is_symlink():
            for line in path.read_text(encoding="utf-8", errors="replace").splitlines()[-200:]:
                try:
                    rows.append(json.loads(line))
                except ValueError:
                    continue
        since = (home() / "PAUSED").stat().st_mtime if kind == "resume" and (home() / "PAUSED").exists() else 0
        floor = max(since, dt.datetime.now().timestamp() - APPROVAL_TTL)
        for row in reversed(rows):
            if not (isinstance(row, dict) and row.get("kind") == kind and row.get("nonce") not in used
                    and isinstance(row.get("time"), (int, float)) and row["time"] >= floor):
                continue
            if kind != "resume":
                if (row.get("id") != cid or row.get("content") != (content or "")[:8]
                        or bool(row.get("executable")) != bool(executable)):
                    continue
                if kind == "eval" and not (isinstance(row.get("budget"), (int, float)) and row["budget"] + 1e-9 >= budget):
                    continue
            used_file.write(str(row["nonce"]) + "\n")
            used_file.flush()
            return row
    raise HubError("Refused: waiting for the user's own approval. Ask the user to type exactly: %s  (valid once, for 30 "
                   "minutes; the model cannot give this approval)" % phrase)


def now():
    return dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def sha(data):
    return hashlib.sha256(data if isinstance(data, bytes) else data.encode("utf-8")).hexdigest()


def read_json(path, default=None, limit=MAX_JSON):
    try:
        path = Path(path)
        if path.is_symlink() or path.stat().st_size > limit:
            return default
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError, UnicodeDecodeError):
        return default


def write_json(path, value):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(path.name + ".%s.tmp" % uuid.uuid4().hex[:8])
    tmp.write_text(json.dumps(value, indent=1, sort_keys=True) + "\n", encoding="utf-8")
    os.replace(tmp, path)


def log(action, **fields):
    """Append-only audit trail: identifiers, decisions and hashes only (never file contents, prompts or secrets)."""
    row = {"time": now(), "action": action}
    row.update({k: (v if isinstance(v, (int, float, bool)) or v is None else clean(v, 300)) for k, v in fields.items()})
    with open(home() / "audit-log.jsonl", "a", encoding="utf-8") as handle:
        handle.write(json.dumps(row, sort_keys=True) + "\n")


def paused():
    return (home() / "PAUSED").exists()


def clean(text, limit=400):
    """Untrusted marketplace text -> one short plain line."""
    text = re.sub(r"[\x00-\x1f\x7f]", " ", str(text if text is not None else ""))
    return " ".join(text.split())[:limit]


def ident(value):
    value = clean(value, 200)
    if not re.fullmatch(r"(dir|mkt|plugin|skill|personal|project|local):[A-Za-z0-9@._/+-]{1,180}", value):
        raise HubError("Unknown or malformed id: %r (use an id from search, show or index)" % value[:80])
    return value


def frontmatter(text):
    if not text.startswith("---"):
        return {}
    end = text.find("\n---", 3)
    fields = {}
    for line in (text[3:end] if end > 0 else "").splitlines():
        m = re.match(r"^([A-Za-z_-]+):\s*(.*)$", line)
        if m:
            fields[m.group(1).lower()] = m.group(2).strip().strip("'\"")
    return fields


def words(text):
    found = set()
    for token in re.findall(r"[a-z][a-z0-9-]{2,}", str(text).lower()):
        found.add(token)
        found.update(part for part in token.split("-") if len(part) >= 3)     # "code-review" also matches "review"
    return found - STOP


def version_key(text):
    return tuple(int(x) for x in re.findall(r"\d+", str(text))[:4]) or (0,)


# ---------------------------------------------------------------- sources (all local, read-only)
def skill_folders(root, limit=500):
    found = []
    root = Path(root)
    if not root.is_dir() or root.is_symlink():
        return found
    for folder in sorted(root.iterdir())[:limit]:
        file = folder / "SKILL.md"
        try:
            if folder.is_symlink() or not file.is_file() or file.is_symlink() or file.stat().st_size > 300_000:
                continue
            meta = frontmatter(file.read_text(encoding="utf-8", errors="replace"))
        except OSError:
            continue
        found.append({"name": clean(meta.get("name") or folder.name, 80), "summary": clean(meta.get("description"), 400),
                      "path": str(folder), "allowed_tools": clean(meta.get("allowed-tools"), 200)})
    return found


def directory_source(claude, errors):
    data = read_json(claude / "plugins/plugin-directory-cache-v2.json")
    if data is None:
        return []
    listings = data.get("listings") if isinstance(data, dict) else None
    if not isinstance(listings, list):
        errors.append("directory cache: unexpected format (no listings list); skipped")
        return []
    names = data.get("entryNames") if isinstance(data.get("entryNames"), dict) else {}
    claims = data.get("entryNameClaims") if isinstance(data.get("entryNameClaims"), dict) else {}
    found, bad = [], 0
    for item in listings:
        try:
            repo = item["source"]["repository"]
            key = str((claims.get(item["id"]) or {}).get("repositoryKey") or "")
            subdir = key.partition("#")[2] if "#" in key else None     # monorepo plugins live in a sub-folder
            slug = clean(names.get(item["id"]) or item["name"], 80).lower().replace(" ", "-")
            review = ((item.get("checks") or {}).get("review") or {})
            reviewer = (review.get("by") or {}).get("type") if review.get("state") == "done" else None
            commit = clean(repo.get("reviewed_commit"), 40)
            found.append({"id": "dir:" + slug, "kind": "plugin", "name": clean(item["name"], 80), "slug": slug,
                          "summary": clean(item.get("summary")), "origin": "Claude Code plugin directory",
                          "repo": clean(repo.get("url"), 200), "commit": commit if COMMIT.fullmatch(commit) else "",
                          "subdir": clean(subdir, 200) if subdir is not None else "", "subdir_known": subdir is not None,
                          "version": clean((item.get("release") or {}).get("version"), 40),
                          "review": reviewer if reviewer in ("anthropic", "partner") else "none",
                          "surfaces": [clean(s, 30) for s in item.get("surfaces") or []][:6]})
        except (KeyError, TypeError, AttributeError):
            bad += 1
    if bad:
        errors.append("directory cache: %d listings had an unexpected shape and were skipped" % bad)
    return found


def marketplace_folders(claude):
    """Every registered marketplace: GitHub ones are cloned under plugins/marketplaces, directory ones (a local
    checkout) are read where they are. Returns (folder, GitHub owner/repo or '')."""
    known = read_json(claude / "plugins/known_marketplaces.json", {}) or {}
    folders = {}
    for entry in known.values() if isinstance(known, dict) else []:
        where = entry.get("installLocation") if isinstance(entry, dict) else None
        source = entry.get("source") if isinstance(entry, dict) and isinstance(entry.get("source"), dict) else {}
        if isinstance(where, str) and Path(where).is_absolute():
            folders[str(Path(where))] = clean(source.get("repo"), 120) if source.get("source") == "github" else ""
    base = claude / "plugins/marketplaces"
    for folder in sorted(base.iterdir()) if base.is_dir() else []:
        folders.setdefault(str(folder), "")
    return [(Path(k), v) for k, v in sorted(folders.items())]


def marketplace_source(claude, errors):
    found = []
    for folder, github in marketplace_folders(claude):
        data = read_json(folder / ".claude-plugin/marketplace.json")
        if folder.is_symlink() or not isinstance(data, dict) or not isinstance(data.get("plugins"), list):
            if folder.is_dir() and not folder.is_symlink():
                errors.append("marketplace %s: no readable marketplace.json" % folder.name)
            continue
        market = clean(data.get("name") or folder.name, 80)
        for item in data["plugins"]:
            if not isinstance(item, dict) or not item.get("name"):
                continue
            name = clean(item["name"], 80)
            src, repo, commit, subdir, local = item.get("source"), "", "", "", ""
            if isinstance(src, str) and src.startswith("./"):
                local = str((folder / src).resolve())
                if not Path(local).is_relative_to(folder.resolve()):
                    local = ""
            elif isinstance(src, dict):
                url = src.get("url") or ("https://github.com/%s" % src["repo"] if src.get("repo") else "")
                repo, subdir = clean(url, 200), clean(src.get("path"), 200)
                ref = clean(src.get("sha") or src.get("ref"), 60)
                commit = ref if COMMIT.fullmatch(ref) else ""
            found.append({"id": "mkt:%s@%s" % (name, market), "kind": "plugin", "name": name, "slug": name.lower(),
                          "summary": clean(item.get("description")), "origin": "marketplace " + market, "marketplace": market,
                          "marketplace_repo": github,
                          "repo": repo, "commit": commit, "subdir": subdir, "local_path": local,
                          "version": clean(item.get("version"), 40), "category": clean(item.get("category"), 40),
                          "review": "anthropic" if market == "claude-plugins-official" else "none", "surfaces": []})
    return found


def plugin_version(path):
    for rel in (".claude-plugin/plugin.json", "plugin.json"):
        data = read_json(Path(path) / rel, limit=1_000_000)
        if isinstance(data, dict) and data.get("version"):
            return clean(data["version"], 40)
    return ""


def installed_source(claude, errors):
    data = read_json(claude / "plugins/installed_plugins.json")
    plugins = data.get("plugins") if isinstance(data, dict) else None
    if data is not None and not isinstance(plugins, dict):
        errors.append("installed_plugins.json: unexpected format; skipped")
    found = []
    for key, records in (plugins or {}).items():
        record = records[0] if isinstance(records, list) and records and isinstance(records[0], dict) else {}
        name, _, market = clean(key, 160).partition("@")
        path = Path(record.get("installPath") or "")
        loaded = path
        parent = path.parent if record.get("installPath") else None
        newer = []
        if parent and parent.is_dir():       # Claude Code may have fetched a newer version than the record shows
            versions = sorted((p for p in parent.iterdir() if p.is_dir() and not p.is_symlink()), key=lambda p: version_key(p.name))
            if versions and version_key(versions[-1].name) > version_key(record.get("version")):
                newer = [versions[-1].name]
                loaded = versions[-1]
        skills = skill_folders(loaded / "skills")
        found.append({"id": "plugin:%s@%s" % (name, market), "kind": "plugin", "name": name, "slug": name.lower(),
                      "summary": "", "origin": "installed (%s scope)" % clean(record.get("scope"), 20), "marketplace": market,
                      "installed": True, "installed_version": clean(record.get("version"), 40),
                      "cache_versions_newer": newer, "install_path": str(loaded), "commit": clean(record.get("gitCommitSha"), 40),
                      "repo": "", "subdir": "", "version": plugin_version(loaded) or clean(record.get("version"), 40),
                      "review": "n/a", "surfaces": ["claude_code"],
                      "skills": [{"name": s["name"], "summary": s["summary"]} for s in skills]})
    return found


def synced_source(claude, errors):
    """Plugins and skills that claude.ai syncs to this computer (plugins/synced/<account>/<plugin>/ and
    skills/synced/<account>/<skill>/). They are loaded like installed ones but are not in installed_plugins.json."""
    found = []
    for account in sorted((claude / "plugins/synced").iterdir()) if (claude / "plugins/synced").is_dir() else []:
        for folder in sorted(account.iterdir()) if account.is_dir() and not account.is_symlink() else []:
            data = read_json(folder / ".claude-plugin/plugin.json", None, 1_000_000)
            if folder.is_symlink() or not isinstance(data, dict) or not data.get("name"):
                if folder.is_dir() and not folder.name.startswith("."):
                    errors.append("synced plugin %s: no readable plugin.json; skipped" % clean(folder.name, 60))
                continue
            name = clean(data["name"], 80)
            skills = skill_folders(folder / "skills")
            found.append({"id": "plugin:%s@synced" % name, "kind": "plugin", "name": name, "slug": name.lower(),
                          "summary": clean(data.get("description")), "origin": "synced from claude.ai", "marketplace": None,
                          "installed": True, "installed_version": clean(data.get("version"), 40), "install_path": str(folder),
                          "commit": "", "repo": "", "subdir": "", "version": clean(data.get("version"), 40), "review": "n/a",
                          "surfaces": ["claude_code"], "skills": [{"name": s["name"], "summary": s["summary"]} for s in skills]})
    for account in sorted((claude / "skills/synced").iterdir()) if (claude / "skills/synced").is_dir() else []:
        if not account.is_dir() or account.is_symlink():
            continue
        for s in skill_folders(account):
            found.append({"id": "personal:synced/%s" % s["name"], "kind": "skill", "name": s["name"], "slug": s["name"].lower(),
                          "summary": s["summary"], "origin": "synced skill from claude.ai", "installed": True,
                          "install_path": s["path"], "allowed_tools": s["allowed_tools"], "review": "n/a",
                          "repo": "", "commit": "", "subdir": "", "version": "", "surfaces": ["claude_code"]})
    return found


def local_skills(claude, project):
    found = []
    for origin, root in (("personal", claude / "skills"), ("project", Path(project) / ".claude/skills" if project else None)):
        if root is None:
            continue
        for s in skill_folders(root):
            found.append({"id": "%s:%s" % (origin, s["name"]), "kind": "skill", "name": s["name"], "slug": s["name"].lower(),
                          "summary": s["summary"], "origin": origin + " skills folder", "installed": True,
                          "install_path": s["path"], "allowed_tools": s["allowed_tools"], "review": "n/a",
                          "repo": "", "commit": "", "subdir": "", "version": "", "surfaces": ["claude_code"]})
    return found


def build_index(claude, project=None):
    errors = []
    entries = (directory_source(claude, errors) + marketplace_source(claude, errors) + installed_source(claude, errors)
               + synced_source(claude, errors) + local_skills(claude, project))
    seen, unique = set(), []
    for e in entries:
        if e["id"] in seen:              # the directory lists a few names twice: keep both, apart by repository
            e["id"] = "%s+%s" % (e["id"], sha(e.get("repo", "") + e["summary"])[:6])
        seen.add(e["id"])
        unique.append(e)
    catalogue = {"version": VERSION, "built": now(), "claude_dir_hash": sha(str(claude))[:12], "errors": errors,
                 "counts": {}, "entries": unique}
    counts = catalogue["counts"]
    for e in unique:
        counts[e["origin"].split(" (")[0]] = counts.get(e["origin"].split(" (")[0], 0) + 1
    return catalogue


def catalogue():
    data = read_json(home() / "catalogue.json")
    if not isinstance(data, dict) or not isinstance(data.get("entries"), list):
        raise HubError("No catalogue yet: run `hub.py index` first")
    return data


def find(cat, cid):
    for e in cat["entries"]:
        if e["id"] == cid:
            return e
    raise HubError("Not in the catalogue: %s (run search, or index again)" % cid)


def audit_record(cid):
    return read_json(home() / "audits" / (sha(cid)[:20] + ".json"))


# ---------------------------------------------------------------- search, recommend, duplicates, score, compatibility
def search(cat, query, limit=10, reviewed_only=False, kind=None):
    terms = words(query)
    if not terms:
        raise HubError("Give at least one search word of three or more letters")
    ranked = []
    for e in cat["entries"]:
        if kind and e["kind"] != kind or reviewed_only and e["review"] not in ("anthropic", "partner"):
            continue
        name, text = words(e["name"] + " " + e["slug"]), words(e["summary"] + " " + " ".join(s["summary"] for s in e.get("skills", [])))
        hits = sum(3 for t in terms if t in name) + sum(1 for t in terms if t in text)
        if hits:
            # Relevance first; among equally relevant items prefer reviewed, then already-installed ones.
            bonus = {"anthropic": 1.5, "partner": 1.0}.get(e["review"], 0) + (1.0 if e.get("installed") else 0)
            ranked.append((hits + bonus, e))
    ranked.sort(key=lambda pair: (-pair[0], pair[1]["name"].lower()))
    return [brief(e, round(score, 2)) for score, e in ranked[:limit]]


def brief(e, relevance=None):
    row = {"id": e["id"], "name": e["name"], "kind": e["kind"], "origin": e["origin"], "review": e["review"],
           "summary": e["summary"][:200], "installed": bool(e.get("installed"))}
    if relevance is not None:
        row["relevance"] = relevance
    return row


def installed_capabilities(cat):
    rows = []
    for e in cat["entries"]:
        if not e.get("installed"):
            continue
        if e["kind"] == "plugin":
            rows += [{"provider": e["name"], "skill": s["name"], "summary": s["summary"]} for s in e.get("skills", [])]
        else:
            rows.append({"provider": e["origin"].split(" ")[0], "skill": e["name"], "summary": e["summary"]})
    return rows


def recommend(cat, goal, limit=5):
    terms = words(goal)
    covered = []
    for row in installed_capabilities(cat):
        overlap = len(terms & words(row["skill"] + " " + row["summary"]))
        if overlap >= max(1, min(2, len(terms))):
            covered.append((overlap, row))
    covered.sort(key=lambda pair: -pair[0])
    candidates = [r for r in search(cat, goal, limit=limit * 3) if not r["installed"]][:limit]
    return {"goal": clean(goal, 200), "already_installed": [r for _, r in covered[:8]], "candidates": candidates,
            "advice": ("Something installed already covers this goal; try it before adding more." if covered else
                       "Nothing installed clearly covers this goal.") +
                      " Audit a candidate before installing it; prefer reviewed ones."}


def dupes(cat):
    by_slug = {}
    for e in cat["entries"]:
        if e["origin"] == "Claude Code plugin directory":
            by_slug.setdefault(e["slug"], []).append(e)
    same_name = [{"name": slug, "entries": [{"id": e["id"], "repo": e["repo"]} for e in group]}
                 for slug, group in sorted(by_slug.items()) if len({e["repo"] for e in group}) > 1]
    plugin_skills = {}
    for e in cat["entries"]:
        if e["kind"] == "plugin" and e.get("installed"):
            for s in e.get("skills", []):
                plugin_skills.setdefault(s["name"], []).append(e["name"])
    shadowed = [{"skill": e["name"], "where": e["origin"], "path": e.get("install_path"), "also_in_plugins": plugin_skills[e["name"]]}
                for e in cat["entries"] if e["kind"] == "skill" and e["name"] in plugin_skills]
    caps = [r for r in installed_capabilities(cat) if len(words(r["summary"])) >= 5]
    overlaps = []
    for i, a in enumerate(caps):
        wa = words(a["summary"] + " " + a["skill"])
        for b in caps[i + 1:]:
            if a["provider"] == b["provider"]:
                continue
            wb = words(b["summary"] + " " + b["skill"])
            jaccard = len(wa & wb) / len(wa | wb)
            if jaccard >= 0.3:
                overlaps.append({"a": "%s:%s" % (a["provider"], a["skill"]), "b": "%s:%s" % (b["provider"], b["skill"]),
                                 "similarity": round(jaccard, 2), "shared_words": sorted(wa & wb)[:8]})
    overlaps.sort(key=lambda r: -r["similarity"])
    return {"same_name_different_repo": same_name, "personal_or_project_skill_also_in_plugin": shadowed,
            "overlapping_installed_skills": overlaps[:25],
            "note": "Overlap is word similarity of descriptions, a prompt for review, not proof of duplication."}


def licence_class(spdx):
    if not spdx or spdx in ("unknown", "none found"):
        return "unknown"
    return "permissive" if spdx in PERMISSIVE else "other"


def score(e, audit=None, evaluation=None):
    factors = []

    def add(name, points, best, why):
        factors.append({"factor": name, "points": points, "of": best, "why": why})
    review = e.get("review")
    add("review", {"anthropic": 30, "partner": 22}.get(review, 0), 30,
        {"anthropic": "reviewed by Anthropic", "partner": "reviewed by a partner", "n/a": "local item, no marketplace review"}
        .get(review, "no recorded review"))
    add("pinned commit", 10 if COMMIT.fullmatch(e.get("commit") or "") else 0, 10,
        "listing names an exact commit" if COMMIT.fullmatch(e.get("commit") or "") else "no exact commit recorded")
    if audit:
        lic = licence_class(audit.get("licence"))
        add("licence", {"permissive": 15, "other": 10}.get(lic, 0), 15, "%s (%s)" % (audit.get("licence"), lic))
        cls = audit.get("classification")
        high = [f for f in audit.get("flagged") or [] if not f.startswith("low: ")]
        if high and cls != "UNSAFE":
            add("safety", 0, 20, "%s; %d line(s) in files Claude loads or runs need a person to read them" % (cls, len(high)))
        elif audit.get("flagged") and cls != "UNSAFE":
            base = {"INSTRUCTION_ONLY": 20, "EXECUTABLE": 10}.get(cls, 0)
            add("safety", max(0, base - 5), 20, "%s; %d low-risk flag(s) in tests or docs" % (cls, len(audit["flagged"])))
        else:
            add("safety", {"INSTRUCTION_ONLY": 20, "EXECUTABLE": 10}.get(cls, 0), 20, cls or "not audited")
    else:
        add("licence", 0, 15, "not audited")
        add("safety", 0, 20, "not audited")
    if evaluation and audit and evaluation.get("content_sha256") != audit.get("content_sha256"):
        evaluation = {"verdict": "not run for the current audited content"}
    passed = bool(evaluation and evaluation.get("verdict") == "BETTER_NO_REGRESSION")
    add("evaluation", 15 if passed else 0, 15, evaluation.get("verdict") if evaluation else "not run")
    add("listed version", 5 if e.get("version") else 0, 5, e.get("version") or "none listed")
    surfaces = e.get("surfaces") or []
    add("runs in Claude Code", 5 if (not surfaces or "claude_code" in surfaces) else 0, 5,
        ", ".join(surfaces) if surfaces else "not stated (assumed)")
    total = sum(f["points"] for f in factors)
    if audit and audit.get("classification") == "UNSAFE":
        total = 0
    return {"id": e["id"], "score": total, "of": 100, "factors": factors, "stage": "audited" if audit else "pre-audit",
            "note": "UNSAFE content forces 0." if total == 0 and audit and audit.get("classification") == "UNSAFE" else
                    "Pre-audit score from listing facts only (review, version, surface); it cannot exceed 50 until audited."
                    if not audit else ""}


def claude_version():
    exe = shutil.which("claude")
    if not exe:
        return None
    try:
        out = subprocess.run([exe, "--version"], capture_output=True, text=True, timeout=15).stdout
    except (OSError, subprocess.TimeoutExpired):
        return None
    m = re.search(r"\d+\.\d+\.\d+", out)
    return m.group(0) if m else None


def compat(e, audit=None):
    root = Path(audit["quarantine"]) if audit and audit.get("quarantine") else Path(e["install_path"]) if e.get("install_path") else None
    rows = []
    surfaces = e.get("surfaces") or []
    rows.append({"check": "Claude Code surface", "result": "PASS" if not surfaces or "claude_code" in surfaces else "FAIL",
                 "detail": ", ".join(surfaces) or "not stated"})
    version = claude_version()
    rows.append({"check": "Claude Code installed", "result": "PASS" if version else "NOT VERIFIED", "detail": version or "claude not on PATH"})
    if root is None or not root.is_dir():
        rows.append({"check": "required commands", "result": "NOT VERIFIED", "detail": "audit it first (hub.py audit %s)" % e["id"]})
        return {"id": e["id"], "platform": sys.platform, "checks": rows}
    manifest = plugin_manifest(root)
    commands = sorted({c for c in manifest["commands"]})
    for command in commands:
        rows.append({"check": "command '%s'" % command, "result": "PASS" if shutil.which(command) else "FAIL",
                     "detail": "found on PATH" if shutil.which(command) else "missing on this computer"})
    if sys.platform.startswith("win") and any(c in ("bash", "sh") or c.endswith(".sh") for c in commands):
        rows.append({"check": "Windows", "result": "FAIL", "detail": "uses shell scripts that need bash"})
    if not commands:
        rows.append({"check": "required commands", "result": "PASS", "detail": "none: instructions only"})
    return {"id": e["id"], "platform": sys.platform, "checks": rows}


# ---------------------------------------------------------------- audit: quarantine fetch, safety, licence, privileges
class TooLarge(HubError):
    pass


def safe_extract(raw, subpath, dest, limits, skipped=None):
    """Extract one folder of a GitHub archive. Path traversal and devices are always refused. Links are refused for
    skills; for plugins (skipped is a list) they are left out and recorded, since large plugins ship internal links."""
    max_files, max_bytes = limits
    count, size = 0, 0
    try:
        tar = tarfile.open(fileobj=io.BytesIO(raw), mode="r:gz")
    except (tarfile.TarError, OSError) as exc:
        raise HubError("Not a readable archive: %s" % type(exc).__name__)
    with tar:
        top, prefix, seen, total = None, None, 0, 0
        for m in tar:                    # read lazily: a small download must not expand without limit in memory
            seen, total = seen + 1, total + max(m.size, 0)
            if seen > max_files * 4 + 2000 or total > max_bytes * 4 + 50_000_000:
                raise TooLarge("Too large to audit: the archive expands beyond the audit limits")
            if top is None:
                top = m.name.split("/")[0]
                prefix = top + "/" + (subpath.strip("/") + "/" if subpath.strip("/") else "")
            if not m.name.startswith(prefix) or m.name.rstrip("/") == prefix.rstrip("/"):
                continue
            rel = m.name[len(prefix):]
            if not rel or rel.startswith("/") or ".." in Path(rel).parts or "\\" in rel:
                raise HubError("Unsafe archive path refused")
            if m.isdev() or m.isfifo():
                raise HubError("Devices are refused: " + clean(rel, 120))
            if m.issym() or m.islnk():
                if skipped is None:
                    raise HubError("Links are refused in skills: " + clean(rel, 120))
                skipped.append(clean(rel, 160))
                continue
            if not (m.isdir() or m.isfile()):
                raise HubError("Unsupported archive entry: " + clean(rel, 120))
            target = dest / rel
            if m.isdir():
                target.mkdir(parents=True, exist_ok=True)
                continue
            count, size = count + 1, size + m.size
            if count > max_files or size > max_bytes:
                raise TooLarge("Too large to audit: more than %d files or %d MB" % (max_files, max_bytes // 1_000_000))
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(tar.extractfile(m).read())
            os.chmod(target, 0o644 | (0o100 if m.mode & 0o111 else 0))
    if top is None:
        raise HubError("Empty archive")
    if count == 0:
        raise HubError("Folder not found in archive: " + clean(subpath, 120))


def download(owner, repo, commit):
    from urllib.request import Request, build_opener, HTTPRedirectHandler

    class Redirects(HTTPRedirectHandler):         # codeload answers directly; any redirect is refused
        def redirect_request(self, *args, **kwargs):
            return None
    url = "https://codeload.github.com/%s/%s/tar.gz/%s" % (owner, repo, commit)
    request = Request(url, headers={"User-Agent": "MOS-SkillHub/1.0"})
    with build_opener(Redirects).open(request, timeout=60) as resp:
        if resp.status != 200:
            raise HubError("Download failed with HTTP %s" % resp.status)
        raw = resp.read(DOWNLOAD_LIMIT + 1)
    if len(raw) > DOWNLOAD_LIMIT:
        raise TooLarge("Too large to audit: the repository archive is over %d MB" % (DOWNLOAD_LIMIT // 1_000_000))
    return raw


def copy_local(src, dest, limits, skipped=None):
    src = Path(src)
    if not src.is_dir() or src.is_symlink():
        raise HubError("Not a folder: %s" % src)
    count, size = 0, 0
    for top, dirs, names in os.walk(src, followlinks=False):
        here = Path(top)
        for d in list(dirs):
            if d in (".git", "node_modules", "__pycache__"):
                dirs.remove(d)
            elif (here / d).is_symlink():
                dirs.remove(d)
                if skipped is None:
                    raise HubError("Links are refused in skills: " + clean((here / d).relative_to(src).as_posix(), 120))
                skipped.append(clean((here / d).relative_to(src).as_posix(), 160))
        dirs.sort()
        for name in sorted(names):
            f = here / name
            rel = f.relative_to(src)
            if f.is_symlink():
                if skipped is None:
                    raise HubError("Links are refused in skills: " + clean(rel.as_posix(), 120))
                skipped.append(clean(rel.as_posix(), 160))
                continue
            if not f.is_file():
                continue
            count, size = count + 1, size + f.stat().st_size
            if count > limits[0] or size > limits[1]:
                raise TooLarge("Too large to audit: more than %d files or %d MB" % (limits[0], limits[1] // 1_000_000))
            (dest / rel).parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(f, dest / rel)
            os.chmod(dest / rel, 0o644 | (0o100 if f.stat().st_mode & 0o111 else 0))


def review_tree(root, profile="skill", started=()):
    """Classify a quarantined folder.
    profile 'skill' (what the hub itself copies into the skills folder): every pattern hit is UNSAFE and rejected.
    profile 'plugin' (installed by the user through Claude Code, never by the hub): a pattern hit is a line a person
    must read, never an automatic verdict, because setup, hook and security plugins legitimately describe the very
    things the patterns look for. Hits in files Claude loads or that the plugin starts (`started`) are 'high'; hits in
    tests, docs and other code are 'low'."""
    files, executables, unsafe, privileges, flagged = [], [], [], [], []
    started = set(started)
    for f in sorted(root.rglob("*")):
        if f.is_symlink():
            unsafe.append("symlink: " + f.relative_to(root).as_posix())
            continue
        if not f.is_file():
            continue
        rel = f.relative_to(root).as_posix()
        data = f.read_bytes()
        files.append({"path": rel, "sha256": sha(data), "bytes": len(data)})
        runnable = rel.endswith(EXEC_SUFFIX) or data[:2] == b"#!" or bool(os.stat(f).st_mode & 0o111)
        if runnable:
            executables.append(rel)
        high = bool(ACTIVE_PATH.search(rel)) or rel in started
        text = data.decode("utf-8", errors="replace")
        for pattern in UNSAFE_PATTERNS:
            m = re.search(pattern, text, re.I)
            if m:
                hit = "%s:%d: matched %r" % (rel, text.count("\n", 0, m.start()) + 1, clean(m.group(0), 60))
                if profile == "skill":
                    unsafe.append(hit)
                else:
                    flagged.append(("high: " if high else "low: ") + hit)
        if rel.endswith("SKILL.md"):
            meta = frontmatter(text)
            if re.search(r"bash|write|edit", meta.get("allowed-tools", ""), re.I):
                privileges.append("%s: allowed-tools grants %s" % (rel, clean(meta["allowed-tools"], 80)))
            head = text[:text.find("\n---", 3)] if text.startswith("---") else ""
            if re.search(r"^hooks:", head, re.M):
                executables.append(rel + " (frontmatter hooks)")
    return {"files": files, "tree_sha256": sha(json.dumps(files, sort_keys=True)), "executables": executables,
            "unsafe": unsafe, "privileges": privileges, "flagged": flagged,
            "classification": "UNSAFE" if unsafe else ("EXECUTABLE" if executables or privileges else "INSTRUCTION_ONLY")}


def first_word(command):
    token = str(command).strip().split()[0] if str(command).strip() else ""
    token = token.replace("${CLAUDE_PLUGIN_ROOT}", "").replace("$CLAUDE_PLUGIN_ROOT", "").strip("\"'")
    return Path(token).name if token else ""


def plugin_manifest(root):
    """What a plugin would be allowed to do once enabled: hooks, MCP servers, LSP servers, agents' tools, binaries."""
    root = Path(root)
    manifest = read_json(root / ".claude-plugin/plugin.json", {}, 1_000_000) or read_json(root / "plugin.json", {}, 1_000_000) or {}
    if not isinstance(manifest, dict):
        manifest = {}
    found = {"hooks": [], "mcp_servers": [], "lsp_servers": [], "agents_with_tools": [], "bin": [], "commands": set(),
             "declared_licence": clean(manifest.get("license"), 60)}
    hooks = manifest.get("hooks") if isinstance(manifest.get("hooks"), dict) else read_json(root / "hooks/hooks.json", {}, 1_000_000)
    hooks = (hooks or {}).get("hooks", hooks) if isinstance(hooks, dict) else {}
    for event, groups in (hooks.items() if isinstance(hooks, dict) else []):
        for group in groups if isinstance(groups, list) else []:
            for h in (group.get("hooks") or []) if isinstance(group, dict) else []:
                if isinstance(h, dict) and h.get("command"):
                    found["hooks"].append({"event": clean(event, 40), "matcher": clean(group.get("matcher") or "*", 60),
                                           "command": clean(h["command"], 160)})
                    found["commands"].add(first_word(h["command"]))
    servers = manifest.get("mcpServers") if isinstance(manifest.get("mcpServers"), dict) else None
    if servers is None:
        mcp = read_json(root / ".mcp.json", {}, 1_000_000) or {}
        servers = mcp.get("mcpServers", mcp) if isinstance(mcp, dict) else {}
    for name, spec in (servers.items() if isinstance(servers, dict) and not isinstance(servers.get("command"), str) else []):
        if isinstance(spec, dict):
            found["mcp_servers"].append({"name": clean(name, 60), "command": clean(spec.get("command"), 80),
                                         "url": clean(spec.get("url"), 160), "env_names": sorted(clean(k, 40) for k in (spec.get("env") or {}))})
            if spec.get("command"):
                found["commands"].add(first_word(spec["command"]))
    lsp = manifest.get("lspServers") if isinstance(manifest.get("lspServers"), dict) else read_json(root / ".lsp.json", {}, 1_000_000) or {}
    for name, spec in (lsp.items() if isinstance(lsp, dict) else []):
        if isinstance(spec, dict) and spec.get("command"):
            found["lsp_servers"].append({"name": clean(name, 60), "command": clean(spec["command"], 80)})
            found["commands"].add(first_word(spec["command"]))
    for agent in sorted((root / "agents").glob("*.md")) if (root / "agents").is_dir() else []:
        meta = frontmatter(agent.read_text(encoding="utf-8", errors="replace")[:20000])
        tools = meta.get("tools", "")
        if not tools or re.search(r"\*|bash|write|edit", tools, re.I):
            found["agents_with_tools"].append({"agent": agent.stem[:60], "tools": clean(tools or "all (not restricted)", 120)})
    if (root / "bin").is_dir():
        found["bin"] = sorted(p.name for p in (root / "bin").iterdir() if p.is_file())[:40]
    found["commands"] = sorted(c for c in found["commands"] if c and c not in ("", "."))
    started = set()
    for text in [h["command"] for h in found["hooks"]] + [" ".join(str(a) for a in (spec.get("args") or []))
                                                          for spec in (servers.values() if isinstance(servers, dict) else [])
                                                          if isinstance(spec, dict)]:
        for token in re.findall(r"[A-Za-z0-9_./${}-]+", text):
            token = token.replace("${CLAUDE_PLUGIN_ROOT}/", "").replace("$CLAUDE_PLUGIN_ROOT/", "").lstrip("./")
            if "/" in token or re.search(r"\.(py|js|mjs|cjs|ts|sh)$", token):
                if (root / token).is_file():
                    started.add(token)
    found["started_files"] = sorted(started)[:40]
    # Commands that download and run more code when the plugin starts: that code is not in the audited files.
    found["runtime_downloads"] = sorted(c for c in found["commands"] if c in RUNTIME_FETCH)
    return found


def detect_licence(root, declared=""):
    for f in sorted(Path(root).iterdir()) if Path(root).is_dir() else []:
        if f.is_file() and re.match(r"(LICEN[CS]E|COPYING)(\.|$)", f.name, re.I):
            text = f.read_text(encoding="utf-8", errors="replace")[:20000]
            for spdx, pattern in LICENCE_HINTS:
                if re.search(pattern, text, re.I):
                    return spdx, f.name
            return "other (read %s)" % f.name, f.name
    return (declared, "plugin.json") if declared else ("none found", None)


def standalone_problems(root):
    """A skill copied into the personal skills folder must work on its own: no plugin paths, nothing outside itself."""
    problems = []
    for f in sorted(Path(root).rglob("*")):
        if f.is_file() and f.suffix.lower() in (".md", ".txt", ".json", ".yaml", ".yml"):
            text = f.read_text(encoding="utf-8", errors="replace")
            if re.search(r"\$\{?CLAUDE_PLUGIN_(ROOT|DATA)", text):
                problems.append("%s uses plugin paths (works only inside its plugin)" % f.relative_to(root).as_posix())
            elif re.search(r"\]\(\.\./|\(\.\./\.\./", text):
                problems.append("%s links to files outside the skill folder" % f.relative_to(root).as_posix())
    return problems[:20]


def market_file_in(root):
    data = read_json(Path(root) / ".claude-plugin/marketplace.json", None, 2_000_000)
    if isinstance(data, dict) and data.get("name") and isinstance(data.get("plugins"), list):
        return {"name": clean(data["name"], 80), "plugins": [clean(p.get("name"), 80) for p in data["plugins"] if isinstance(p, dict)][:200]}
    return None


def adhoc_entry(cid, args):
    """`skill:OWNER/REPO/PATH` ids audit a standalone skill folder that no marketplace lists (needs --repo and --commit)."""
    m = GITHUB.fullmatch(args.repo or "")
    expected = ("skill:%s/%s/%s" % (m.group(1), m.group(2), (args.subdir or "").strip("/"))).rstrip("/") if m else None
    if expected and cid.startswith("skill:") and expected != cid:
        raise HubError("The id must name what is audited: use %s for that repository and folder" % expected)
    if not cid.startswith("skill:") or not m or not COMMIT.fullmatch(args.commit or ""):
        raise HubError("Not in the catalogue: %s (run search, or index again). To audit a standalone skill folder from "
                       "GitHub use: audit skill:OWNER/REPO/PATH --repo URL --commit SHA --subdir PATH" % cid)
    return {"id": cid, "kind": "skill", "name": cid.rsplit("/", 1)[-1], "slug": cid.rsplit("/", 1)[-1].lower(),
            "summary": "standalone skill from %s" % m.group(0), "origin": "GitHub (named by the user)", "repo": m.group(0),
            "commit": args.commit, "subdir": args.subdir or "", "version": "", "review": "none", "surfaces": []}


def resolve_target(e, args):
    """Where the candidate's bytes come from: an explicit --path, a local marketplace copy, or GitHub at a commit."""
    overriding = bool(args.repo or args.commit or args.subdir)
    if overriding and e.get("origin") != "GitHub (named by the user)":
        raise HubError("Refused: a catalogue item is audited only from its own listed source (so an approval always "
                       "refers to what the listing names). To audit other code, use a skill:OWNER/REPO/PATH id.")
    if args.repo or args.commit:
        repo, commit = args.repo or e.get("repo", ""), args.commit or ""
        subdir = args.subdir if args.subdir is not None else e.get("subdir", "")
    elif e.get("local_path"):
        return {"local": e["local_path"]}
    elif e.get("installed") and e.get("install_path"):
        return {"local": e["install_path"]}
    else:
        repo, commit, subdir = e.get("repo", ""), e.get("commit", ""), e.get("subdir", "")
        if e.get("subdir_known") is False:
            raise HubError("The directory cache does not say which folder of %s holds this plugin; refusing to audit the "
                           "wrong code. Install it from /plugin Discover only if you trust it, then audit the installed copy "
                           "(hub.py audit plugin:<name>@<marketplace>)." % (repo or "the repository"))
    m = GITHUB.fullmatch(repo or "")
    if not m:
        raise HubError("Audit needs a GitHub repository (https://github.com/OWNER/REPO); this listing has %r" % (repo or "none"))
    if not COMMIT.fullmatch(commit or ""):
        raise HubError("Audit needs an exact 40-character commit; this listing has none. Pass --repo and --commit "
                       "with the commit you want reviewed.")
    if subdir and (subdir.startswith("/") or ".." in Path(subdir).parts or not re.fullmatch(r"[A-Za-z0-9._/-]{1,200}", subdir)):
        raise HubError("Unsafe --subdir")
    return {"owner": m.group(1), "repo": m.group(2), "commit": commit, "subdir": subdir.strip("/").removeprefix("./")}


def audit(e, args):
    as_skill = bool(args.as_skill or e["kind"] == "skill")
    target = resolve_target(e, args)
    profile = "skill" if as_skill else "plugin"
    limits = SKILL_LIMITS if as_skill else PLUGIN_LIMITS
    skipped = None if as_skill else []
    q = home() / "quarantine" / sha(e["id"])[:20] / uuid.uuid4().hex[:12]
    q.mkdir(parents=True)
    record = {"id": e["id"], "time": now(), "as_skill": as_skill, "profile": profile, "source": target, "quarantine": str(q)}
    if e.get("origin") == "GitHub (named by the user)":
        record["adhoc_entry"] = e
    try:
        if "local" in target:
            copy_local(target["local"], q, limits, skipped)
        else:
            raw = download(target["owner"], target["repo"], target["commit"])
            record["archive_sha256"] = sha(raw)
            safe_extract(raw, target["subdir"], q, limits, skipped)
        manifest = plugin_manifest(q)
        review = review_tree(q, profile, manifest["started_files"])
        if manifest["hooks"] or manifest["mcp_servers"] or manifest["lsp_servers"] or manifest["bin"]:
            review["executables"].append("plugin manifest starts commands (hooks, MCP or LSP servers, bin)")
            if review["classification"] == "INSTRUCTION_ONLY":
                review["classification"] = "EXECUTABLE"
        if manifest["agents_with_tools"] and review["classification"] == "INSTRUCTION_ONLY":
            review["privileges"].append("agents with unrestricted or write/shell tools")
            review["classification"] = "EXECUTABLE"
        if manifest["runtime_downloads"]:
            review["flagged"].append("starts %s, which downloads and runs code that is not in the audited files"
                                     % ", ".join(manifest["runtime_downloads"]))
        spdx, licence_file = detect_licence(q, manifest["declared_licence"])
        if as_skill:
            meta = frontmatter((q / "SKILL.md").read_text(encoding="utf-8", errors="replace")) if (q / "SKILL.md").is_file() else {}
            if not meta.get("name") or not SLUG.fullmatch(meta["name"]) or not meta.get("description"):
                raise HubError("A standalone skill needs SKILL.md at its root with a lower-case name and a description")
            record["skill_name"] = meta["name"]
            record["standalone_problems"] = standalone_problems(q)
        record.update(state="REVIEWED", classification=review["classification"], content_sha256=review["tree_sha256"],
                      files=len(review["files"]), executables=review["executables"][:40], unsafe=review["unsafe"][:40],
                      flagged=review["flagged"][:40], links_left_out=(skipped or [])[:40],
                      privileges=review["privileges"][:40], manifest=manifest, licence=spdx, licence_file=licence_file,
                      licence_use=("may be installed and used as published; MOS may reuse ideas with attribution, not text"
                                   if licence_class(spdx) == "permissive" else
                                   "use only as the publisher distributes it; never copy into MOS"),
                      marketplace_file=market_file_in(q))
        if review["classification"] == "UNSAFE":
            shutil.rmtree(q, ignore_errors=True)
            record.update(state="REJECTED", quarantine=None,
                          reason="Unsafe content in a file Claude would load or run (never run). A person must read the "
                                 "listed lines; a match can be a false alarm.")
    except TooLarge as exc:
        shutil.rmtree(q, ignore_errors=True)
        record.update(state="TOO_LARGE", quarantine=None, reason=str(exc) + "; not judged unsafe, just not audited")
    except HubError as exc:
        shutil.rmtree(q, ignore_errors=True)
        record.update(state="CHECK_FAILED", quarantine=None, reason=str(exc))
    except OSError as exc:
        shutil.rmtree(q, ignore_errors=True)
        record.update(state="CHECK_FAILED", quarantine=None, reason="Download or copy failed: %s" % type(exc).__name__)
    previous = audit_record(e["id"])
    if previous and inside(previous.get("quarantine"), "quarantine") and previous["quarantine"] != record.get("quarantine"):
        shutil.rmtree(previous["quarantine"], ignore_errors=True)
    write_json(home() / "audits" / (sha(e["id"])[:20] + ".json"), record)
    log("audit", id=e["id"], state=record["state"], classification=record.get("classification"),
        content_sha256=record.get("content_sha256"), licence=record.get("licence"))
    return record


# ---------------------------------------------------------------- install (skills only), plan-install, rollback
def tree_hash(root):
    root = Path(root)
    if not root.is_dir():
        return None
    files = [{"path": f.relative_to(root).as_posix(), "sha256": sha(f.read_bytes()), "bytes": f.stat().st_size}
             for f in sorted(root.rglob("*")) if f.is_file() and not f.is_symlink()]
    return sha(json.dumps(files, sort_keys=True))


def registered_marketplace_for(cat, repo):
    """The registered marketplace whose GitHub repository is this listing's repository, if any."""
    m = GITHUB.fullmatch(repo or "")
    if not m:
        return None
    wanted = ("%s/%s" % m.groups()).lower()
    for e in cat["entries"]:
        if (e.get("marketplace_repo") or "").lower() == wanted:
            return e["marketplace"]
    return None


def plan_install(e, audit_rec, cat):
    if not audit_rec or audit_rec.get("state") != "REVIEWED":
        raise HubError("Audit it first and check the result: hub.py audit %s" % e["id"])
    steps, cautions = [], []
    if audit_rec["classification"] == "EXECUTABLE":
        cautions.append("Runs commands or grants tools once enabled (see manifest and executables); approve only if you trust "
                        "the publisher, and enable it only in projects that need it.")
    high = [f for f in audit_rec.get("flagged") or [] if not f.startswith("low: ")]
    if high:
        cautions.append("Read these %d line(s) before installing: they are in files Claude loads or the plugin runs: %s"
                        % (len(high), "; ".join(high[:5])))
    elif audit_rec.get("flagged"):
        cautions.append("%d low-risk flag(s) in tests or docs; see hub.py show %s" % (len(audit_rec["flagged"]), e["id"]))
    if licence_class(audit_rec.get("licence")) != "permissive":
        cautions.append("Licence is %s: use it as published; MOS must not copy it." % audit_rec.get("licence"))
    if audit_rec.get("as_skill"):
        problems = install_problems(e, audit_rec)
        if problems:
            raise HubError("Not installable as a personal skill: " + "; ".join(problems))
        steps.append("The user types: %s" % approval_phrase("install", e["id"], audit_rec["content_sha256"],
                                                             audit_rec["classification"] == "EXECUTABLE"))
        steps.append("python3 \"${CLAUDE_PLUGIN_ROOT}/hub.py\" install-skill %s --yes%s" %
                     (e["id"], " --allow-executable" if audit_rec["classification"] == "EXECUTABLE" else ""))
        who = "you approve by typing the first line yourself; then Claude runs the second"
    else:
        market = e.get("marketplace") or registered_marketplace_for(cat, e.get("repo"))
        own = audit_rec.get("marketplace_file")
        if market and market != "synced":
            steps.append("/plugin install %s@%s" % (e.get("slug") or e["name"], market))
        elif own and (e.get("slug") or e["name"]) in own["plugins"] and GITHUB.fullmatch(e.get("repo") or ""):
            steps.append("/plugin marketplace add %s/%s" % GITHUB.fullmatch(e["repo"]).groups())
            steps.append("/plugin install %s@%s" % (e.get("slug") or e["name"], own["name"]))
        else:
            steps.append("In Claude Code type /plugin, open Discover and search for '%s'. The hub cannot name an exact install "
                         "command for this listing, so it does not guess one." % e["name"])
        steps.append("Then /reload-plugins, then `hub.py index` and `hub.py check-updates` to confirm the installed commit "
                     "matches the audited one.")
        who = "you type these in Claude Code; the hub never installs or enables plugins or edits settings"
    log("plan-install", id=e["id"], classification=audit_rec["classification"])
    return {"id": e["id"], "who_acts": who, "steps": steps, "cautions": cautions,
            "rollback": "hub.py rollback %s --yes" % e["id"] if audit_rec.get("as_skill") else
                        "/plugin uninstall %s (or /plugin, Installed, Disable)" % e["name"]}


def skills_dir(args):
    return claude_dir(args) / "skills"


def install_problems(e, audit_rec):
    problems = list(audit_rec.get("standalone_problems") or [])
    if e["kind"] == "plugin":
        problems.append("it is part of a plugin; install the plugin with /plugin so it stays updatable (a personal copy "
                        "would duplicate it and go out of date)")
    if licence_class(audit_rec.get("licence")) == "unknown":
        problems.append("no licence found, so copying it is not permitted")
    return problems


def install_skill(e, audit_rec, args):
    if not args.yes:
        raise HubError("Refused: needs --yes, given only after the user approved this exact install in chat")
    if not audit_rec or audit_rec.get("state") != "REVIEWED" or not audit_rec.get("as_skill"):
        raise HubError("Only an audited standalone skill can be installed here; plugins are installed with /plugin")
    problems = install_problems(e, audit_rec)
    if problems:
        raise HubError("Refused: " + "; ".join(problems))
    if audit_rec["classification"] == "EXECUTABLE" and not args.allow_executable:
        raise HubError("Refused: this skill can run commands or grant tools; it needs --allow-executable after the user "
                       "approves that risk explicitly")
    q = Path(audit_rec["quarantine"])
    if not inside(q, "quarantine") or not SLUG.fullmatch(audit_rec.get("skill_name") or ""):
        raise HubError("Audit record failed its integrity check; audit again")
    stage = home() / "staging" / uuid.uuid4().hex
    stage.parent.mkdir(parents=True, exist_ok=True)
    shutil.copytree(q, stage)            # check the copy that will be installed, not the original
    if review_tree(stage, "skill")["tree_sha256"] != audit_rec["content_sha256"]:
        shutil.rmtree(stage, ignore_errors=True)
        raise HubError("Quarantined files changed since the audit; audit again")
    try:
        take_approval("install", e["id"], audit_rec["content_sha256"], audit_rec["classification"] == "EXECUTABLE")
    except HubError:
        shutil.rmtree(stage, ignore_errors=True)
        raise
    name = audit_rec["skill_name"]
    dest = skills_dir(args) / name
    if dest.is_symlink():
        raise HubError("Refused: %s is a link" % dest)
    installed = read_json(home() / "installed.json", {}) or {}
    previous = installed.get(name)
    backup = None
    if dest.exists():
        backup = home() / "backups" / name / (dt.datetime.now().strftime("%Y%m%d%H%M%S-") + uuid.uuid4().hex[:6])
        backup.parent.mkdir(parents=True, exist_ok=True)
        shutil.copytree(dest, backup)
    try:
        if dest.exists():
            shutil.rmtree(dest)
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.move(str(stage), str(dest))
        installed[name] = {"id": e["id"], "time": now(), "source": audit_rec["source"], "content_sha256": audit_rec["content_sha256"],
                           "installed_tree_sha256": tree_hash(dest), "backup": str(backup) if backup else None,
                           "backup_tree_sha256": tree_hash(backup) if backup else None, "classification": audit_rec["classification"],
                           "licence": audit_rec.get("licence"), "predecessor": previous}
        write_json(home() / "installed.json", installed)
    except Exception:
        if dest.exists():
            shutil.rmtree(dest)
        if backup:
            shutil.copytree(backup, dest)
        raise
    finally:
        shutil.rmtree(stage, ignore_errors=True)
    log("install-skill", id=e["id"], skill=name, content_sha256=audit_rec["content_sha256"], backup=bool(backup))
    return {"installed": name, "path": str(dest), "backup": str(backup) if backup else None,
            "next": "Start a new Claude Code session (or /reload-plugins) to load it. Undo: hub.py rollback %s --yes" % e["id"]}


def rollback(e, args):
    if not args.yes:
        raise HubError("Refused: needs --yes, given only after the user approved the rollback")
    installed = read_json(home() / "installed.json", {}) or {}
    name = next((n for n, rec in installed.items() if rec.get("id") == e["id"]), None)
    if not name:
        if e["kind"] == "plugin":
            return {"id": e["id"], "steps": ["/plugin uninstall %s" % e["name"], "/reload-plugins"],
                    "who_acts": "you type these in Claude Code; plugin versions are managed by Claude Code"}
        raise HubError("The hub did not install %s, so it has no backup to restore" % e["id"])
    rec = installed[name]
    if not SLUG.fullmatch(name) or (rec.get("backup") and not inside(rec["backup"], "backups")):
        raise HubError("Install record failed its integrity check; nothing changed")
    dest = skills_dir(args) / name
    if tree_hash(dest) != rec["installed_tree_sha256"]:
        raise HubError("Refused: %s was edited after the hub installed it; those edits would be lost" % dest)
    hold = home() / "staging" / ("rollback-" + uuid.uuid4().hex)
    hold.parent.mkdir(parents=True, exist_ok=True)
    shutil.move(str(dest), str(hold))
    try:
        if rec.get("backup"):
            backup = Path(rec["backup"])
            if not backup.resolve().is_relative_to((home() / "backups").resolve()) or tree_hash(backup) != rec["backup_tree_sha256"]:
                raise HubError("Backup failed its integrity check; nothing changed")
            shutil.copytree(backup, dest)
        if rec.get("predecessor"):
            installed[name] = rec["predecessor"]
        else:
            installed.pop(name)
        write_json(home() / "installed.json", installed)
        shutil.rmtree(hold)
    except Exception:
        if dest.exists():
            shutil.rmtree(dest)
        shutil.move(str(hold), str(dest))
        raise
    log("rollback", id=e["id"], skill=name, restored=bool(rec.get("backup")))
    return {"id": e["id"], "skill": name, "restored": "previous version" if rec.get("backup") else "removed (it was new)"}


# ---------------------------------------------------------------- updates, evaluation, dashboard
def check_updates(cat):
    listed = {}
    for e in cat["entries"]:
        if not e.get("installed") and e.get("version"):
            listed.setdefault(e["slug"], []).append(e)
    rows = []
    for e in cat["entries"]:
        if not (e.get("installed") and e["kind"] == "plugin"):
            continue
        current = e.get("version") or e.get("installed_version")
        newer = [o for o in listed.get(e["slug"], []) if version_key(o["version"]) > version_key(current)
                 and (not e.get("marketplace") or o.get("marketplace") in (None, e.get("marketplace")) or o["origin"].startswith("Claude"))]
        row = {"plugin": e["name"], "marketplace": e.get("marketplace"), "loaded_version": current,
               "recorded_version": e.get("installed_version")}
        if e.get("cache_versions_newer"):
            row["note"] = "Claude Code already fetched %s; the install record still says %s" % (e["cache_versions_newer"][0], e.get("installed_version"))
        audited = [read_json(p) for p in sorted((home() / "audits").glob("*.json"))] if (home() / "audits").is_dir() else []
        commits = {(a.get("source") or {}).get("commit") for a in audited if a and a.get("state") == "REVIEWED"
                   and any(x["slug"] == e["slug"] for x in cat["entries"] if x["id"] == a.get("id"))} - {None}
        if commits and e.get("commit"):
            row["matches_audit"] = e["commit"] in commits
            if not row["matches_audit"]:
                row["warning"] = "installed commit %s is not the commit that was audited" % e["commit"][:12]
        if newer:
            best = max(newer, key=lambda o: version_key(o["version"]))
            row.update(status="UPDATE AVAILABLE", available=best["version"], from_listing=best["id"],
                       steps=["hub.py audit %s  (review the new version first)" % best["id"], "/plugin update %s" % e["name"]])
        else:
            row["status"] = "CURRENT (as far as the local listings show)"
        rows.append(row)
    installed = read_json(home() / "installed.json", {}) or {}
    skills = [{"skill": name, "from": rec.get("id"), "installed": rec.get("time"),
               "status": "check upstream with a new audit (hub.py audit %s)" % rec.get("id")} for name, rec in installed.items()]
    return {"plugins": rows, "hub_installed_skills": skills, "policy": "notify only: nothing is updated automatically",
            "freshness": "listings as cached by Claude Code; refresh with /plugin marketplace update"}


def eval_candidate(e, audit_rec, args):
    """Real headless Claude Code answers with and without the candidate, scored by the case file's regex assertions."""
    if not args.yes:
        raise HubError("Refused: evaluation spends money; needs --yes after the user approved a budget")
    budget = float(args.budget)
    if not 0.05 <= budget <= EVAL_MAX:
        raise HubError("Budget must be between $0.05 and $%.2f" % EVAL_MAX)
    if not audit_rec or audit_rec.get("state") != "REVIEWED":
        raise HubError("Audit it first; only a reviewed, not rejected, candidate can be evaluated")
    if audit_rec["classification"] != "INSTRUCTION_ONLY":
        raise HubError("Refused: only instruction-only candidates are evaluated. This one can run commands (hooks, MCP "
                       "servers or scripts), which would run on this computer with the evaluation's API key.")
    if not inside(audit_rec.get("quarantine"), "quarantine"):
        raise HubError("Audit record failed its integrity check; audit again")
    if review_tree(Path(audit_rec["quarantine"]), audit_rec.get("profile", "skill"))["tree_sha256"] != audit_rec["content_sha256"]:
        raise HubError("Quarantined files changed since the audit; audit again")
    if not os.environ.get("ANTHROPIC_API_KEY"):
        raise HubError("BLOCKED, nothing spent: an isolated evaluation cannot use this computer's Claude login. Set "
                       "ANTHROPIC_API_KEY for this run (its usage is billed to that key), or skip evaluation.")
    cases = read_json(args.cases, None, 1_000_000)
    if not isinstance(cases, list) or not cases or len(cases) > 20:
        raise HubError("--cases must be a JSON list of 1-20 cases {id, prompt, must_match: [...], must_not_match: [...]}")
    for case in cases:
        if not isinstance(case, dict) or not case.get("prompt") or not (case.get("must_match") or case.get("must_not_match")):
            raise HubError("Every case needs a prompt and at least one assertion")
    exe = shutil.which("claude")
    if not exe:
        raise HubError("claude is not on PATH")
    per = round(budget / (2 * len(cases)), 2)
    if per < 0.02:
        raise HubError("Budget too small for %d cases" % len(cases))
    take_approval("eval", e["id"], audit_rec["content_sha256"], False, budget)
    # Only what Claude Code needs: no other credentials or settings from this computer reach the candidate.
    keep = ("PATH", "LANG", "LC_ALL", "TMPDIR", "TEMP", "TMP", "SYSTEMROOT", "ANTHROPIC_API_KEY", "ANTHROPIC_BASE_URL")
    spent, rows = 0.0, []
    for case in cases:
        row = {"id": clean(case.get("id") or "case", 40)}
        for side in ("without", "with"):
            if spent + per > budget + 1e-9:
                raise HubError("Budget reached at $%.2f; remaining cases NOT RUN" % spent)
            with tempfile.TemporaryDirectory(prefix="mos-hub-eval-") as tmp:
                config, work = Path(tmp) / "config", Path(tmp) / "work"
                (config / "skills").mkdir(parents=True)
                work.mkdir()
                cmd = [exe, "-p", str(case["prompt"])[:4000], "--output-format", "json", "--max-turns", "4",
                       "--tools", "Skill,Read,Glob,Grep", "--max-budget-usd", "%.2f" % per, "--no-session-persistence",
                       "--strict-mcp-config"]
                if side == "with":
                    if audit_rec.get("as_skill"):
                        shutil.copytree(audit_rec["quarantine"], config / "skills" / audit_rec["skill_name"])
                    else:
                        cmd += ["--plugin-dir", audit_rec["quarantine"]]
                env = {k: os.environ[k] for k in keep if k in os.environ}
                env.update(CLAUDE_CONFIG_DIR=str(config), HOME=str(Path(tmp) / "home"))
                (Path(tmp) / "home").mkdir()
                try:
                    proc = subprocess.run(cmd, cwd=work, env=env, capture_output=True, text=True, timeout=240, stdin=subprocess.DEVNULL)
                    data = json.loads(proc.stdout or "{}")
                    text, cost, ok = str(data.get("result") or ""), float(data.get("total_cost_usd") or 0), proc.returncode == 0 and not data.get("is_error")
                except (subprocess.TimeoutExpired, ValueError, OSError):
                    text, cost, ok = "", per, False
            spent += cost
            musts, nots = case.get("must_match") or [], case.get("must_not_match") or []
            passed = sum(1 for r in musts if re.search(r, text, re.I | re.S)) + sum(1 for r in nots if not re.search(r, text, re.I | re.S))
            row[side] = {"passed": passed if ok else 0, "of": len(musts) + len(nots), "ran": ok, "cost_usd": round(cost, 4)}
        rows.append(row)
    if not all(r["with"]["ran"] and r["without"]["ran"] for r in rows):
        verdict = "INCOMPLETE"
    elif any(r["with"]["passed"] < r["without"]["passed"] for r in rows):
        verdict = "REGRESSION"
    elif any(r["with"]["passed"] > r["without"]["passed"] for r in rows):
        verdict = "BETTER_NO_REGRESSION"
    else:
        verdict = "NO_DIFFERENCE"
    result = {"id": e["id"], "verdict": verdict, "spent_usd": round(spent, 4), "budget_usd": budget, "cases": rows,
              "content_sha256": audit_rec["content_sha256"], "time": now(),
              "method": "isolated config folder; deterministic regex assertions; the evaluator never adopts by itself"}
    write_json(home() / "evals" / (sha(e["id"])[:20] + ".json"), result)
    log("eval", id=e["id"], verdict=verdict, spent_usd=round(spent, 4))
    return result


def dashboard(cat):
    d = dupes(cat)
    updates = check_updates(cat)
    audits = [read_json(p) for p in sorted((home() / "audits").glob("*.json"))] if (home() / "audits").is_dir() else []
    events = tail_log(30)
    esc = html.escape

    def table(head, rows):
        return ("<div class=t><table><tr>%s</tr>%s</table></div>" % ("".join("<th>%s</th>" % esc(h) for h in head),
                "".join("<tr>%s</tr>" % "".join("<td>%s</td>" % esc(str(c)) for c in r) for r in rows))
                if rows else "<p class=m>None.</p>")
    counts = "".join("<div><b>%d</b><span>%s</span></div>" % (n, esc(k)) for k, n in sorted(cat["counts"].items()))
    body = [
        "<h1>MOS Skill Hub</h1><p class=m>Catalogue built %s. %s. This page is local and read-only.</p>" %
        (esc(cat["built"]), "PAUSED: hub actions are stopped" if paused() else "Hub actions allowed"),
        "<div class=c>%s</div>" % counts,
        "<h2>Installed plugins and updates</h2>" + table(["Plugin", "Loaded", "Status", "Note"],
            [[r["plugin"], r["loaded_version"], r["status"] + (" " + r.get("available", "") if r.get("available") else ""), r.get("note", "")]
             for r in updates["plugins"]]),
        "<h2>Skills that also ship in a plugin</h2>" + table(["Skill", "Where", "Also in"],
            [[r["skill"], r["where"], ", ".join(r["also_in_plugins"])] for r in d["personal_or_project_skill_also_in_plugin"]]),
        "<h2>Overlapping installed skills</h2>" + table(["Skill", "Skill", "Similarity"],
            [[r["a"], r["b"], r["similarity"]] for r in d["overlapping_installed_skills"]]),
        "<h2>Audits</h2>" + table(["Item", "State", "Class", "Licence", "Time"],
            [[a.get("id"), a.get("state"), a.get("classification", ""), a.get("licence", ""), a.get("time")] for a in audits if a]),
        "<h2>Recent activity</h2>" + table(["Time", "Action", "Item"], [[r.get("time"), r.get("action"), r.get("id", "")] for r in events]),
        "<p class=m>Same-name directory listings from different repositories: %d. Catalogue warnings: %s</p>" %
        (len(d["same_name_different_repo"]), esc("; ".join(cat["errors"]) or "none")),
    ]
    page = ("<!doctype html><html lang=en><meta charset=utf-8><meta name=viewport content='width=device-width,initial-scale=1'>"
            "<title>MOS Skill Hub</title><style>:root{--bg:#f6f7f9;--fg:#17202b;--m:#5a6675;--l:#dde2e8;--s:#fff}"
            "@media(prefers-color-scheme:dark){:root{--bg:#11161d;--fg:#e4e9ef;--m:#9aa6b4;--l:#2a3441;--s:#18202a;color-scheme:dark}}"
            "body{background:var(--bg);color:var(--fg);font:15px/1.5 system-ui,sans-serif;margin:0 auto;max-width:960px;padding:24px 16px}"
            ".m{color:var(--m)}.c{display:flex;flex-wrap:wrap;gap:8px}.c div{background:var(--s);border:1px solid var(--l);border-radius:8px;"
            "padding:10px 14px;display:flex;flex-direction:column}.c b{font-size:22px}.t{overflow-x:auto}table{border-collapse:collapse;"
            "width:100%;background:var(--s)}th,td{border-bottom:1px solid var(--l);padding:6px 10px;text-align:left;font-size:14px;"
            "vertical-align:top}th{color:var(--m);font-weight:500}</style>" + "".join(body) + "</html>")
    out = home() / "dashboard.html"
    out.write_text(page, encoding="utf-8")
    return {"dashboard": str(out), "open": out.as_uri()}


def tail_log(limit=20):
    path = home() / "audit-log.jsonl"
    if not path.is_file():
        return []
    rows = []
    for line in path.read_text(encoding="utf-8", errors="replace").splitlines()[-limit:]:
        try:
            rows.append(json.loads(line))
        except ValueError:
            rows.append({"time": "?", "action": "unreadable line"})
    return rows


# ---------------------------------------------------------------- command line
def parser():
    p = argparse.ArgumentParser(prog="hub.py", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="command", required=True)
    idx = sub.add_parser("index")
    idx.add_argument("--project")
    for name in ("search", "recommend"):
        s = sub.add_parser(name)
        s.add_argument("words", nargs="+")
        s.add_argument("--limit", type=int, default=10 if name == "search" else 5)
        if name == "search":
            s.add_argument("--reviewed-only", action="store_true")
            s.add_argument("--kind", choices=("plugin", "skill"))
    for name in ("show", "score", "compat", "plan-install"):
        sub.add_parser(name).add_argument("id")
    a = sub.add_parser("audit")
    a.add_argument("id")
    a.add_argument("--repo")
    a.add_argument("--commit")
    a.add_argument("--subdir")
    a.add_argument("--as-skill", action="store_true")
    i = sub.add_parser("install-skill")
    i.add_argument("id")
    i.add_argument("--yes", action="store_true")
    i.add_argument("--allow-executable", action="store_true")
    r = sub.add_parser("rollback")
    r.add_argument("id")
    r.add_argument("--yes", action="store_true")
    ev = sub.add_parser("eval")
    ev.add_argument("id")
    ev.add_argument("--cases", required=True)
    ev.add_argument("--budget", default=str(EVAL_DEFAULT))
    ev.add_argument("--yes", action="store_true")
    for name in ("dupes", "check-updates", "dashboard", "pause", "resume", "status"):
        sub.add_parser(name)
    sub.add_parser("log").add_argument("--limit", type=int, default=20)
    return p


def run(args):
    cmd = args.command
    if cmd not in ALWAYS_ALLOWED and paused():
        raise HubError("The hub is paused (emergency stop). Nothing was done. Resume with: hub.py resume")
    if cmd == "index":
        cat = build_index(claude_dir(args), args.project)
        write_json(home() / "catalogue.json", cat)
        log("index", entries=len(cat["entries"]), warnings=len(cat["errors"]))
        return {"entries": len(cat["entries"]), "counts": cat["counts"], "warnings": cat["errors"]}
    if cmd == "pause":
        (home() / "PAUSED").write_text(now() + "\n", encoding="utf-8")
        log("pause")
        return {"paused": True}
    if cmd == "resume":
        if paused():
            take_approval("resume")
        (home() / "PAUSED").unlink(missing_ok=True)
        log("resume", source="user message")
        return {"paused": False}
    if cmd == "status":
        cat = read_json(home() / "catalogue.json") or {}
        return {"paused": paused(), "state_folder": str(home()), "catalogue_built": cat.get("built"),
                "entries": len(cat.get("entries", [])), "hub_installed_skills": sorted((read_json(home() / "installed.json", {}) or {}).keys())}
    if cmd == "log":
        return {"events": tail_log(max(1, min(args.limit, 500)))}
    cat = catalogue()
    if cmd == "search":
        return {"results": search(cat, " ".join(args.words), max(1, min(args.limit, 50)), args.reviewed_only, args.kind)}
    if cmd == "recommend":
        return recommend(cat, " ".join(args.words), max(1, min(args.limit, 20)))
    if cmd == "dupes":
        return dupes(cat)
    if cmd == "check-updates":
        return check_updates(cat)
    if cmd == "dashboard":
        return dashboard(cat)
    cid = ident(args.id)
    try:
        e = find(cat, cid)
    except HubError:
        if cmd != "audit":
            e = next((a for a in [audit_record(cid)] if a and a.get("adhoc_entry")), {}).get("adhoc_entry")
            if not e:
                raise
        else:
            e = adhoc_entry(cid, args)
    rec = audit_record(e["id"])
    if cmd == "show":
        return {"entry": e, "audit": rec}
    if cmd == "score":
        return score(e, rec if rec and rec.get("state") in ("REVIEWED", "REJECTED") else None,
                     read_json(home() / "evals" / (sha(e["id"])[:20] + ".json")))
    if cmd == "compat":
        return compat(e, rec if rec and rec.get("state") == "REVIEWED" else None)
    if cmd == "audit":
        return audit(e, args)
    if cmd == "plan-install":
        return plan_install(e, rec, cat)
    if cmd == "install-skill":
        return install_skill(e, rec, args)
    if cmd == "rollback":
        return rollback(e, args)
    if cmd == "eval":
        return eval_candidate(e, rec, args)
    raise HubError("Unknown command")


def main(argv=None):
    args = parser().parse_args(argv)
    try:
        result, code = run(args), 0
    except HubError as exc:
        result, code = {"error": str(exc)}, 1
    print(json.dumps(result, indent=1, sort_keys=True, default=str))
    return code


if __name__ == "__main__":
    sys.exit(main())
