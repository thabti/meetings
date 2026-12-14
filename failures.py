#!/usr/bin/env python3
"""Failed background work, with retry backoff, so a broken item is not retried (and paid for) on every sync.

Append-only log: Digests/state/failures.jsonl, one line per event:
  {"ts": ..., "job": "research", "key": "<meeting id>", "title": "...", "error": "..."}   a failure
  {"ts": ..., "job": "research", "key": "<meeting id>", "ok": true}                       a later success
An item that failed n times in a row is retried after BACKOFF_H[n-1] hours; after len(BACKOFF_H) + 1 failures it is
skipped until you run it by hand (dashboard button or an explicit id), which always runs.
Usage limits ("limit", "resets") are not the item's fault and are not recorded.
"""
import datetime as dt
import json
import os
import re
import socket
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import compat  # noqa: E402
import digest  # noqa: E402

LOG = os.path.join(digest.ROOT, "Digests", "state", "failures.jsonl")
BACKOFF_H = [1, 6, 24]
JOB_NAMES = {"research": "Web research", "enrich": "Email & Drive", "prep": "Meeting prep", "gemini": "Google Meet import",
             "actions": "Action items", "jira": "Jira & Confluence", "attachments": "Email attachments",
             "project_context": "Project context", "dedupe": "Duplicate actions", "decisions": "Decision inbox",
             "chat": "Google Chat spaces"}
LIMIT = re.compile(r"usage limit|rate[ -]?limit|limit (?:reached|exceeded)|reached your .*limit|hit your .*limit|"
                   r"resets? (?:at|in|on)\b|\b429\b|quota|overloaded|too many requests", re.I)


def is_limit(msg):
    """True when an error is a usage/rate limit: not the item's fault (don't back off), stop the batch."""
    return bool(LIMIT.search(str(msg or "")))


_NET = {"t": 0.0, "ok": True}


def online(max_age=20):
    """True when the internet is reachable (AI providers, Gmail, Drive). Cached for max_age seconds."""
    if time.time() - _NET["t"] < max_age:
        return _NET["ok"]
    ok = False
    for host in ("api.anthropic.com", "www.google.com", "1.1.1.1"):
        try:
            socket.create_connection((host, 443), timeout=3).close()
            ok = True
            break
        except OSError:
            continue
    _NET.update(t=time.time(), ok=ok)
    return ok


def offline_exit(what):
    """Scripts call this first: with no internet, skip quietly (the dashboard runs them again when it's back)."""
    if not online(max_age=0):
        print(f"{_now():%F %T} {what}: offline, skipped (runs again when the internet is back)", flush=True)
        sys.exit(0)


def _now():
    return dt.datetime.now().astimezone()


_CACHE = {"sig": None, "state": {}}


def _read():
    """Every record; a broken line (half-written, sync conflict) is skipped, not the whole log."""
    out = []
    try:
        with open(LOG, encoding="utf-8", errors="replace") as f:
            for line in f:
                try:
                    if line.strip():
                        out.append(json.loads(line))
                except ValueError:
                    continue
    except OSError:
        pass
    return out


def _state():
    """(job, key) -> {"n": consecutive failures, "ts": last failure, "error", "title"} (re-read only when the log changes)"""
    try:
        st_ = os.stat(LOG)
        sig = (LOG, st_.st_mtime_ns, st_.st_size)
    except OSError:
        sig = (LOG, None, None)
    if _CACHE["sig"] == sig:
        return _CACHE["state"]
    st = {}
    for r in _read():
        k = (r.get("job"), r.get("key"))
        if r.get("ok"):
            st.pop(k, None)
        else:
            s = st.setdefault(k, {"n": 0})
            s.update(n=s["n"] + 1, ts=r.get("ts"), error=r.get("error", ""), title=r.get("title") or s.get("title", ""))
    _CACHE.update(sig=sig, state=st)
    return st


def next_retry(s):
    """When a failing item may run again (None = gave up)."""
    if s["n"] > len(BACKOFF_H):
        return None
    return dt.datetime.fromisoformat(s["ts"]) + dt.timedelta(hours=BACKOFF_H[s["n"] - 1])


def should_try(job, key):
    s = _state().get((job, key))
    if not s:
        return True
    nr = next_retry(s)
    return nr is not None and _now() >= nr


def _append(rec):
    os.makedirs(os.path.dirname(LOG), exist_ok=True)
    with open(LOG, "a", encoding="utf-8") as f:
        compat.lock(f)
        f.write(json.dumps(rec, ensure_ascii=False) + "\n")
        f.flush()
        compat.unlock(f)


def record(job, key, error=None, title=""):
    """Call after every attempt: error=None for success (only logged when it clears an earlier failure)."""
    if error is None:
        if (job, key) in _state():
            _append({"ts": _now().isoformat(timespec="seconds"), "job": job, "key": key, "ok": True})
        return
    msg = str(error)
    if is_limit(msg) or not online(max_age=0):
        return  # usage limits and lost connections are not the item's fault
    _append({"ts": _now().isoformat(timespec="seconds"), "job": job, "key": key, "title": title[:160], "error": msg[:1000]})


def attention(days=7):
    """Items still failing, newest first, for the dashboard."""
    cutoff = _now() - dt.timedelta(days=days)
    out = []
    for (job, key), s in _state().items():
        ts = dt.datetime.fromisoformat(s["ts"])
        if ts < cutoff:
            continue
        nr = next_retry(s)
        out.append({"job": job, "job_name": JOB_NAMES.get(job, job), "key": key, "title": s.get("title", ""),
                    "failures": s["n"], "last": s["ts"], "error": s.get("error", ""),
                    "retry_at": nr.isoformat(timespec="minutes") if nr else None})
    return sorted(out, key=lambda x: x["last"], reverse=True)


def claude_error(r):
    """A readable reason from a failed `claude -p --output-format json` run (the JSON's result, not its first bytes)."""
    try:
        out = json.loads(r.stdout)
        why = out.get("result") or out.get("subtype") or ""
        if out.get("api_error_status"):
            why = f"API {out['api_error_status']}: {why}"
        if why:
            return f"claude failed: {str(why).strip()[:600]}"
    except (ValueError, AttributeError):
        pass
    return f"claude failed: {(r.stderr or '').strip()[:600] or (r.stdout or '')[:600]}"


if __name__ == "__main__":
    for a in attention(days=30):
        print(f"{a['last']}  {a['job_name']}: {a['title'] or a['key']} · {a['failures']}x · "
              f"{'retry ' + a['retry_at'] if a['retry_at'] else 'gave up (run it by hand)'}\n    {a['error'][:300]}")
