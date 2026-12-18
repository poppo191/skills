#!/usr/bin/env python3
"""Report whether Claude is subscribed with 40%+ of each limit left.

Used by audit_due.py and ablate.py before they start long Claude runs.

Asks the claude CLI and starts no model turn. Anything unreadable is a
skip, so a changed CLI can never spend quota by accident. --selftest checks parsing.
"""
import json
import re
import shutil
import subprocess
import sys

MIN_LEFT = 40
UNPAID = {None, "", "free", "guest", "unknown"}


def run(*cmd):
    out = subprocess.run(cmd, capture_output=True, text=True, timeout=60, stdin=subprocess.DEVNULL)
    return json.loads(out.stdout)


def claude_status(auth, usage_text):
    plan = auth.get("subscriptionType") if auth.get("authMethod") == "claude.ai" else None
    # shortcut: per-model weeks (e.g. Fable) are ignored, read them if this check gets pinned to one model
    found = {
        "5h": re.search(r"Current session: (\d+)% used", usage_text),
        "weekly": re.search(r"Current week \(all models\): (\d+)% used", usage_text),
    }
    return plan, {k: 100 - int(m[1]) for k, m in found.items() if m}


def decide(plan, windows):
    if plan in UNPAID:
        return False, f"no paid subscription (plan: {plan or 'none'})"
    if not {"5h", "weekly"} <= windows.keys():
        return False, f"5h and weekly limits not both readable (got: {', '.join(windows) or 'none'})"
    low = [f"{k} {v:.0f}%" for k, v in windows.items() if v < MIN_LEFT]
    return (False, f"under {MIN_LEFT}% left: {', '.join(low)}") if low else (True, "ok")


def read_claude():
    usage = run("claude", "--safe-mode", "-p", "/usage", "--output-format", "json", "--no-session-persistence")
    return claude_status(run("claude", "auth", "status"), usage["result"])


WORKERS = {"claude": ("claude", read_claude)}


def check(name):
    cli, read = WORKERS[name]
    row = {"worker": name, "use": False, "plan": None, "left_percent": {}}
    if not shutil.which(cli):
        return row | {"reason": f"{cli} is not installed"}
    try:
        plan, windows = read()
        use, reason = decide(plan, windows)
    except Exception as e:  # type only: a message could carry account details
        return row | {"reason": f"could not read status ({type(e).__name__})"}
    return row | {"use": use, "plan": plan, "left_percent": {k: round(v) for k, v in windows.items()},
                  "reason": reason}


def selftest():
    ok = {"5h": 100, "weekly": 100}
    assert decide("max", ok)[0]
    assert decide("max", {"5h": 40, "weekly": 40})[0], "exactly 40% is not lower than 40%"
    assert not decide("max", {"5h": 39.9, "weekly": 100})[0]
    assert not decide("max", {"5h": 100, "weekly": 36})[0]
    assert not decide("free", ok)[0] and not decide(None, ok)[0]
    assert not decide("plus", {"weekly": 100})[0] and not decide("plus", {})[0]
    text = "Current session: 30% used · x\nCurrent week (all models): 19% used · x\nCurrent week (Fable): 90% used"
    auth = {"authMethod": "claude.ai", "subscriptionType": "max"}
    assert claude_status(auth, text) == ("max", {"5h": 70, "weekly": 81})
    assert claude_status({"authMethod": "api_key", "subscriptionType": "max"}, text)[0] is None
    print("selftest ok")


if __name__ == "__main__":
    if "--selftest" in sys.argv:
        selftest()
    else:
        print(json.dumps({"workers": [check(w) for w in WORKERS]}, indent=1))
