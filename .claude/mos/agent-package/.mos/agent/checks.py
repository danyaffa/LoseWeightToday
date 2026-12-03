"""Run the host app's checks inside the agent workflow itself.

PRs opened with GITHUB_TOKEN do not trigger the host's other workflows, so the
agent cannot rely on host CI. Checks run with placeholder (non-secret) values and
never with the app's real credentials; install scripts are disabled.
"""
from __future__ import annotations
from common import Blocked, ROOT, assert_no_sensitive_env, run

DEFAULT_INSTALL = ["npm", "ci", "--ignore-scripts", "--no-audit", "--no-fund"]


def run_checks(config, cwd=None):
    assert_no_sensitive_env(config)
    spec = config.get("checks", {})
    placeholders = {str(k): str(v) for k, v in (spec.get("placeholder_env") or {}).items()}
    sensitive = set(config.get("preview_isolation", {}).get("sensitive_keys", []))
    if sensitive & set(placeholders):
        raise Blocked("Placeholder env may not define sensitive credential names")
    commands = spec.get("commands") or []
    if not commands:
        raise Blocked("No checks configured in .mos/config.json")
    results = []
    steps = ([("install", spec.get("install") or DEFAULT_INSTALL)] if (cwd or ROOT).joinpath("package.json").exists() else [])
    steps += [(" ".join(c), c) for c in commands]
    for label, argv in steps:
        if not isinstance(argv, list) or not argv or not all(isinstance(a, str) for a in argv):
            raise Blocked("Invalid check command in config")
        try:
            run(argv, cwd=cwd, extra_env=placeholders, timeout=int(spec.get("timeout_seconds", 1200)))
            results.append({"check": label, "result": "PASS"})
        except Blocked as error:
            results.append({"check": label, "result": "FAIL", "reason": str(error),
                            "output_tail": getattr(error, "output_tail", "")[-1500:]})
            return {"passed": False, "results": results}
    return {"passed": True, "results": results}
