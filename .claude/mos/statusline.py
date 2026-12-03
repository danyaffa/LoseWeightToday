#!/usr/bin/env python3
"""Optional MOS status line for Claude Code's own status bar (the persistent spot at the bottom of the screen).

Enable it yourself in ~/.claude/settings.json (MOS never edits your settings):
  "statusLine": {"type": "command", "command": "python3 <path to this file>"}
Claude Code sends the session details on stdin; this prints one line from the state that MOS's session hook
records from real activity, e.g.  MOS: Building · running the build/tests   (or "MOS: ready" before any work).
Read-only, no network.
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import session  # noqa: E402


def line(event):
    data = session.load(event.get("session_id")) if isinstance(event, dict) else {}
    if not data:
        return "MOS: ready · you can describe a task, ask a question, or say stop"
    text = "MOS: %s · %s" % (data.get("state", "Working"), data.get("activity", ""))
    if data.get("stop"):
        text += " · stop active (say continue to resume)"
    return text[:120]


def main():
    try:
        event = json.loads(sys.stdin.read(65536) or "{}")
    except ValueError:
        event = {}
    print(line(event))
    return 0


if __name__ == "__main__":
    sys.exit(main())
