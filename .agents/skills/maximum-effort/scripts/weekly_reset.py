#!/usr/bin/env python3
"""Read Codex's signed-in weekly quota window; never enable a mode or reset quota."""
import argparse
import json
import math
import os
from pathlib import Path
import select
import shutil
import subprocess
import time

WEEK_MINS = 7 * 24 * 60
APP_CLI = Path("/Applications/ChatGPT.app/Contents/Resources/codex-cli/bin/codex")


def interpret(result, now):
    buckets = result.get("rateLimitsByLimitId") or {}
    fallback = result.get("rateLimits") or {}
    if not isinstance(buckets, dict) or not isinstance(fallback, dict):
        return {"status": "unavailable", "reason": "no verified Codex meter"}
    meter = buckets.get("codex") or (fallback if fallback.get("limitId") == "codex" else None)
    if not isinstance(meter, dict) or meter.get("limitId") not in (None, "codex"):
        return {"status": "unavailable", "reason": "no verified Codex meter"}
    weekly = set()
    for key in ("primary", "secondary"):
        window = meter.get(key)
        if not isinstance(window, dict) or window.get("windowDurationMins") != WEEK_MINS:
            continue
        ts, used = window.get("resetsAt"), window.get("usedPercent")
        if type(ts) is int and now < ts <= now + WEEK_MINS * 60 and type(used) in (int, float) and math.isfinite(used) and 0 <= used <= 100:
            weekly.add((ts, used))
    if len(weekly) != 1:
        return {"status": "unavailable", "reason": "no unambiguous future weekly window"}
    reset, used = weekly.pop()
    left = reset - now
    ordinary = result.get("ordinaryUsageAllowed") is True
    return {"status": "ok", "reset_epoch": reset, "remaining_seconds": left,
            "used_percent": used, "ordinary_usage_allowed": ordinary,
            "offer_window_open": 6 * 3600 <= left <= 8 * 3600 and ordinary and used < 100}


def read_native(cli):
    with subprocess.Popen([cli, "app-server"], stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                          stderr=subprocess.DEVNULL) as p:
        pending = b""
        def send(message):
            p.stdin.write((json.dumps(message) + "\n").encode())
            p.stdin.flush()

        def receive(request):
            nonlocal pending
            deadline = time.monotonic() + 12
            while time.monotonic() < deadline:
                while b"\n" in pending:
                    line, pending = pending.split(b"\n", 1)
                    message = json.loads(line)
                    if message.get("id") == request:
                        if not isinstance(message.get("result"), dict):
                            raise RuntimeError("Read unavailable")
                        return message["result"]
                if not select.select([p.stdout], [], [], max(0, deadline - time.monotonic()))[0]:
                    break
                chunk = os.read(p.stdout.fileno(), 65536)
                if not chunk:
                    break
                pending += chunk
            raise RuntimeError("No response")

        try:
            send({"id": 1, "method": "initialize", "params": {"clientInfo": {
                "name": "maximum_effort_reset_watch", "version": "1.0.0"}}})
            receive(1)
            send({"method": "initialized"})
            send({"id": 2, "method": "account/rateLimits/read",
                  "params": {"excludeResetCreditDetails": True}})
            return receive(2)
        finally:
            if p.poll() is None:
                p.terminate()
                try:
                    p.wait(timeout=2)
                except subprocess.TimeoutExpired:
                    p.kill()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.parse_args()
    cli = shutil.which("codex") or (str(APP_CLI) if APP_CLI.is_file() else None)
    try:
        out = (interpret(read_native(cli), int(time.time())) if cli else
               {"status": "unavailable", "reason": "Codex CLI not found"})
    except (ValueError, OSError, RuntimeError):
        out = {"status": "unavailable", "reason": "Codex account rate limits could not be read"}
    print(json.dumps(out, allow_nan=False))
    return 0 if out["status"] == "ok" else 1


if __name__ == "__main__":
    raise SystemExit(main())
