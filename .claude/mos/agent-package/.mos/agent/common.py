"""Shared core for the Master of All Skills per-app agent.

Standard library only. The agent acts on its host repository only; every rule
comes from .mos/config.json in that repository. Nothing here prints secrets.
"""
from __future__ import annotations
import json
import os
from pathlib import Path
import re
import subprocess

VERSION = "1.3.0"
ROOT = Path(os.environ.get("MOS_HOST_ROOT", ".")).resolve()
CONFIG_PATH = ROOT / ".mos" / "config.json"
REPO = re.compile(r"^[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+$")

# Always protected, whatever the host config says.
BASE_SEGMENTS = {".git", ".github", ".mos", "node_modules", ".next", ".vercel"}
BASE_FILES = {"package.json", "package-lock.json", "yarn.lock", "pnpm-lock.yaml", "vercel.json",
              "firebase.json", "firestore.rules", "storage.rules", ".npmrc"}
NO_HOOKS = ["-c", "core.hooksPath=/dev/null"]


class Blocked(RuntimeError):
    """A safety gate refused. Messages are fixed strings: no secrets or model output."""


def load_config(path=None):
    try:
        data = json.loads(Path(path or CONFIG_PATH).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        raise Blocked("Host config .mos/config.json missing or invalid")
    if not isinstance(data, dict) or data.get("version") != 1:
        raise Blocked("Unsupported .mos/config.json version")
    return data


def host_repo():
    repo = os.environ.get("GITHUB_REPOSITORY", "")
    if not REPO.fullmatch(repo):
        raise Blocked("GITHUB_REPOSITORY missing: the agent only acts on its host repository")
    return repo


def run(argv, cwd=None, extra_env=None, timeout=900, capture=False, keep_env=False, ok_codes=(0,)):
    """Run without a shell. By default only a minimal environment is passed through."""
    if keep_env:
        env = dict(os.environ)
    else:
        env = {k: v for k, v in os.environ.items() if k in ("PATH", "HOME", "LANG", "LC_ALL", "TMPDIR")}
    env.update({"CI": "true", "GIT_TERMINAL_PROMPT": "0"})
    env.update(extra_env or {})
    try:
        proc = subprocess.run(argv, cwd=str(cwd or ROOT), env=env, stdin=subprocess.DEVNULL,
                              stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=timeout)
    except (OSError, subprocess.TimeoutExpired):
        raise Blocked("Command unavailable or timed out (%s)" % argv[0])
    out = proc.stdout.decode("utf-8", errors="replace")
    if proc.returncode not in ok_codes:
        label = argv[0] + ("" if len(argv) < 2 or not argv[1].replace(":", "").isalnum() else " " + argv[1])
        err = Blocked("Command failed (%s) with code %d" % (label, proc.returncode))
        err.output_tail = out[-4000:]
        raise err
    return out if capture else None


def _norm(name):
    return name.replace("\\", "/")


def path_approved(name, approved):
    name = _norm(name)
    if name.startswith("/") or ".." in Path(name).parts:
        return False
    return any(name.startswith(p) if p.endswith("/") else name == p for p in approved)


def path_protected(name, config):
    name = _norm(name)
    prot = config.get("protected", {})
    parts = [p.lower() for p in Path(name).parts]
    segments = BASE_SEGMENTS | {s.lower() for s in prot.get("segments", [])}
    files = BASE_FILES | set(prot.get("files", []))
    if set(parts) & segments or name in files or Path(name).name in BASE_FILES:
        return True
    if Path(name).name.startswith(".env") or name.endswith((".pem", ".key", ".p12")):
        return True
    lowered = name.lower()
    return any(k.lower() in lowered for k in prot.get("keywords", []))


def changed_paths(config, approved, cwd=None):
    """Every changed file, untracked files listed individually (-uall)."""
    raw = run(["git", "status", "--porcelain", "-z", "-uall"], cwd=cwd, capture=True)
    names = []
    for item in raw.split("\x00"):
        if not item:
            continue
        if len(item) < 4 or "R" in item[:2]:
            raise Blocked("Rename or unparseable change requires review")
        name = item[3:]
        if path_protected(name, config):
            raise Blocked("Protected file was modified")
        if not path_approved(name, approved):
            raise Blocked("Change outside approved paths")
        names.append(name)
    if len(names) > int(config.get("repair", {}).get("max_files", 8)):
        raise Blocked("File change limit exceeded")
    return names


def assert_no_sensitive_env(config):
    """The agent never runs with the app's sensitive credentials in its environment."""
    keys = config.get("preview_isolation", {}).get("sensitive_keys", [])
    present = [k for k in keys if os.environ.get(k)]
    if present:
        raise Blocked("Sensitive app credential present in agent environment; refusing to run")


def write_result(name, data):
    out = Path(os.environ.get("MOS_OUT", "mos-out"))
    out.mkdir(parents=True, exist_ok=True)
    (out / (name + ".json")).write_text(json.dumps(data, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps(data, sort_keys=True))
