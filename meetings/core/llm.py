"""Structured-output LLM calls with provider fallback: Antigravity (Gemini) -> Codex -> Claude (default order).

Override with MEETINGS_LLM_ORDER="antigravity,codex,claude" (any subset/order).
Used for text-only work (daily/weekly summaries). Tasks that need Google Gmail/Drive tools
(email context, Gemini import) stay on Claude, which has those connectors.
"""
import copy
import datetime as dt
import hashlib
import json
import os

HERE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))  # the app folder (repo root)
from meetings.core import paths  # noqa: E402
WORK = os.path.expanduser(os.environ.get("MEETINGS_LLM_WORK", "")) or paths.cache("llm-work")   # empty sandbox dir for agents
SCHEMAS = os.path.join(HERE, "schemas")
BINS = {"codex": paths.tool("codex", "CODEX_BIN"),
        "antigravity": paths.tool("agy", "AGY_BIN"),
        "claude": paths.tool("claude", "CLAUDE_BIN")}
from meetings.core import usage  # noqa: E402
from meetings.core import config as _config  # noqa: E402
ORDER = [p.strip() for p in (os.environ.get("MEETINGS_LLM_ORDER") or _config.CFG["llm_order"]).split(",") if p.strip()]
PREFIX = ("Answer directly from the text below. Do not use any tools, do not read or create files, "
          "do not make a plan. Return only the requested JSON.\n\n")


def strict(schema):
    """OpenAI strict schemas: every object closes additionalProperties and requires all its properties."""
    s = copy.deepcopy(schema)

    def walk(n):
        if isinstance(n, dict):
            if n.get("type") == "object" and "properties" in n:
                n["additionalProperties"] = False
                n["required"] = list(n["properties"].keys())
            for v in n.values():
                walk(v)
        elif isinstance(n, list):
            for v in n:
                walk(v)
    walk(s)
    return s


def _schema_file(schema):
    os.makedirs(SCHEMAS, exist_ok=True)
    text = json.dumps(schema, sort_keys=True)
    path = os.path.join(SCHEMAS, f"schema-{hashlib.sha1(text.encode()).hexdigest()[:12]}.json")
    try:
        fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o644)
        with os.fdopen(fd, "w") as f:
            f.write(text)
    except FileExistsError:
        pass
    return path


def _parse(text):
    from meetings.core import jobs
    return jobs.parse_json(text)


def _run(cmd, input_text, timeout):
    """A provider CLI run; a timeout ends its whole process tree (no stray agents left running)."""
    from meetings.core import jobs
    return jobs.run_cli(cmd, input_text, timeout=timeout, cwd=WORK)


def missing_keys(data, schema):
    """Required top-level keys the answer lacks (then the next provider is tried)."""
    return [k for k in schema.get("required", []) if k not in data]


def _codex(prompt, schema, timeout):
    r = _run([BINS["codex"], "exec", "--skip-git-repo-check", "--ephemeral", "-s", "read-only",
              "--output-schema", _schema_file(strict(schema)), "--json", "-"], PREFIX + prompt, timeout)
    msg = None
    for line in r.stdout.splitlines():
        try:
            ev = json.loads(line)
        except ValueError:
            continue
        usage.reported_model(ev.get("model"))
        it = ev.get("item") or {}
        if ev.get("type") == "item.completed" and it.get("type") == "agent_message":
            msg = it.get("text")
        if ev.get("type") in ("error", "turn.failed"):
            raise RuntimeError(json.dumps(ev)[:300])
    if r.returncode != 0 or not msg:
        raise RuntimeError(f"exit {r.returncode}: {r.stderr.strip()[-300:]}")
    return _parse(msg)


def _antigravity(prompt, schema, timeout):
    r = _run([BINS["antigravity"], "-p", PREFIX + prompt, "--output-format", "json",
              "--json-schema", json.dumps(schema), "--sandbox", "--disable-slash-commands",
              "--print-timeout", f"{timeout}s"], None, timeout + 30)
    try:
        out = json.loads(r.stdout or "{}")
    except ValueError:
        out = {}
    usage.reported_model(out.get("model"))
    if r.returncode != 0 or out.get("status") != "SUCCESS":
        raise RuntimeError(f"exit {r.returncode} status {out.get('status')}: {r.stderr.strip()[-300:]}")
    data = out.get("structured_output") or _parse(out.get("response", ""))
    # Antigravity sometimes nests the whole JSON object as a string inside a field: unwrap it
    for k, v in list(data.items()) if isinstance(data, dict) else []:
        if isinstance(v, str) and v.lstrip().startswith("{"):
            try:
                inner = json.loads(v)
            except ValueError:
                continue
            if isinstance(inner, dict) and set(inner) & set(schema.get("properties", {})):
                return inner
    return data


def _claude(prompt, schema, timeout):
    r = _run([BINS["claude"], "-p", "--output-format", "json", "--json-schema", json.dumps(schema),
              "--tools", "", "--no-session-persistence", "--strict-mcp-config"], prompt, timeout)
    if r.returncode != 0:
        usage.claude_stats(r.stdout)
        raise RuntimeError(f"exit {r.returncode}: {(r.stderr.strip() or r.stdout)[-300:]}")
    out = json.loads(r.stdout)
    usage.claude_stats(out)
    return out.get("structured_output") or _parse(out.get("result", ""))


RUNNERS = {"codex": _codex, "antigravity": _antigravity, "claude": _claude}


# a provider that hit its usage limit is skipped for a while (Gemini -> Codex -> Claude carries on without waiting
# for it to fail again on every call); append-only log, newest entry per provider wins
LIMITS = os.path.join(paths.CACHE, "llm-limits.jsonl")
COOLDOWN_MIN = int(os.environ.get("MEETINGS_LLM_COOLDOWN_MIN", "60"))


def limited_until():
    """{provider: datetime until which it is skipped} for limits still in force."""
    from meetings.core import jobs
    now, out = dt.datetime.now().astimezone(), {}
    for r in jobs.read_jsonl(LIMITS):
        try:
            out[r["provider"]] = dt.datetime.fromisoformat(r["until"])
        except (KeyError, ValueError):
            continue
    return {k: v for k, v in out.items() if v > now}


def _mark_limited(name, err):
    os.makedirs(os.path.dirname(LIMITS), exist_ok=True)
    from meetings.core import failures   # the provider's own reset time when it says one ("Resets in 41h1m2s"), at most a week
    after = failures.reset_after(err)
    until = dt.datetime.now().astimezone() + (min(after, dt.timedelta(days=7)) if after else dt.timedelta(minutes=COOLDOWN_MIN))
    with open(LIMITS, "a", encoding="utf-8") as f:
        f.write(json.dumps({"provider": name, "until": until.isoformat(timespec="seconds"), "error": str(err)[:200]}) + "\n")


def run_json(prompt, schema, timeout=900, order=None):
    """Returns (data, provider). Tries each provider in order (default ORDER: Gemini -> Codex -> Claude) until one
    returns a JSON object with every required top-level key. A failure moves on to the next provider; a usage limit
    also benches that provider for COOLDOWN_MIN minutes (unless every provider is benched: then all are tried)."""
    from meetings.core import jobs
    os.makedirs(WORK, exist_ok=True)
    names = [n for n in (order or ORDER) if n in RUNNERS and os.path.exists(BINS[n])]
    benched = limited_until()
    ready = [n for n in names if n not in benched] or names
    for n in names:
        if n not in ready:
            print(f"{dt.datetime.now():%F %T} llm: skipping {n} (usage limit until {benched[n]:%H:%M})", flush=True)
    errors = []
    for name in ready:
        try:
            with usage.measure("llm", name, in_chars=len(prompt)) as event:
                data = RUNNERS[name](prompt, schema, timeout)
                if not isinstance(data, dict):
                    raise ValueError("not a JSON object")
                gap = missing_keys(data, schema)
                if gap:
                    raise ValueError(f"answer lacks {', '.join(gap)}")
                event["data"] = data
                return data, name
        except Exception as ex:  # noqa: BLE001 - any provider failure means: try the next one
            errors.append(f"{name}: {ex}")
            if jobs.is_limit(ex):
                _mark_limited(name, ex)
            print(f"{dt.datetime.now():%F %T} llm: {name} failed, trying next ({str(ex)[:160]})", flush=True)
    raise RuntimeError("all providers failed: " + " | ".join(errors))
