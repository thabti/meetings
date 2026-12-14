# Architecture

How Meetings is put together, for anyone changing it. Rules for contributors (and AI agents) are in
[CLAUDE.md](../CLAUDE.md); features are described in the [guide](GUIDE.md).

## The shape of it

```
 notes come in                 the AI works on them             you use them
 ─────────────                 ────────────────────             ────────────
 sources/export      ─┐        ai/  (enrich, actions,           web/server  ──>  ui/app.html (dashboard)
 sources/gemini_sync  ├─> notes folder (Markdown)  ──>  rollup, projects, prep,  ──>  web/mcp_server (AI apps)
 sources/watch_folder │     + Digests/ (JSON, logs)    decisions…) via core/llm   ask/chat, ask/search
 sources/demo        ─┘                               and core/jobs (Claude CLI)
                               google/ (read-only Gmail, Drive, Calendar, Chat) feeds context to ai/
                               core/taskq (the work queue) decides what runs when, within the AI budget
```

Everything is files: notes are Markdown, every AI result is a new JSON file, every change you make (ticking an
action, connecting meetings, renaming a project) is a new line in a log under `Digests/state/`. Nothing is ever
overwritten, so the newest file or the last line wins, and a backup is simply a copy of the folder.

## The package

| Folder | What it holds | Depends on |
|---|---|---|
| `meetings/core/` | Where things live (`paths`), settings (`config`), cross-platform helpers (`compat`), script names (`scripts`), AI calls (`jobs`: Claude CLI with tools; `llm`: text-only, Gemini → Codex → Claude), failures and limits (`failures`), the work queue (`taskq`), usage tracking (`usage`), note parsing (`digest`), people names (`people`) | the standard library only |
| `meetings/store/` | Small append-only stores in `Digests/state/`: annotations, briefs, categories, overrides, your projects, meeting–project choices, connected meetings; and `backup` (verified archives, restore) | `core` |
| `meetings/sources/` | Where notes come from: Anarlog (`export`), Google Meet notes (`gemini_sync`), full transcripts (`transcripts`), the drop folder (`watch_folder`), the demo (`demo`) | `core`, `google` |
| `meetings/google/` | Read-only Google access: `workspace` (gwscli calls, routing to Claude connectors, health, sign-in), `gws_mcp` (an MCP server so Claude jobs can use gwscli), `gather` (plan → fetch → judge without Claude), mail view and reply drafts, Chat spaces | `core` |
| `meetings/ai/` | The AI jobs, one module each, each runnable on its own (`run.py enrich.py --missing`) | `core`, `store`, `google` |
| `meetings/ask/` | Full-text search (SQLite FTS5, in memory) and the cited chat | `core`, `web.server` (for the data) |
| `meetings/web/` | `server` (HTTP API, payload build and cache, the queue runner), `setup_api` (the /setup page), `mcp_server` (MCP over HTTP and stdio), `cli_login` (sign in to Claude Code / Codex from the page) | everything above |
| `meetings/system/` | Install-side code: `service` (launchd, systemd, Task Scheduler), `cli` (the `meetings` command), `uninstaller` | `core`, `store` |

Modules import each other by package path (`from meetings.core import jobs`) and keep their short names in code
(`jobs.write_new_json(...)`). A few imports happen inside functions to avoid import cycles (for example `server` is
imported lazily by `ask/` and `ai/` modules that need the dashboard's data).

## Entry points (the files at the top)

The installed app is the repository folder. Five small files at the top start the package, so that paths stored
outside the code keep working across versions:

| File | Started by | Runs |
|---|---|---|
| `server.py` | the background service (dashboard job), Docker | `meetings.web.server` |
| `service.py` | the installers, Windows Task Scheduler (`service.py run <job>`) | `meetings.system.service` |
| `meetings.py` | the `meetings` command | `meetings.system.cli` |
| `mcp_server.py` | AI apps (Claude Code, Codex) via their MCP settings | `meetings.web.mcp_server` |
| `run.py <script> [args]` | everything that runs a job: the queue, the dashboard, follow-up chains, the service | the module `meetings.core.scripts.SCRIPTS` maps the name to |

Job names are the historical file names (`enrich.py`, `prep.py`…). They are what the work queue saves
(`Digests/state/queue.jsonl`) and what older installs' service definitions contain, so they never change; moving a
module only means updating its line in `SCRIPTS`. In code, `scripts.cmd("enrich.py", "--missing")` returns the
full command line.

## How work runs

- **The dashboard** (`server.py`) builds one payload from the notes folder and caches it until a file changes;
  the page polls `/api/version` and reloads data when it changes.
- **The work queue** (`core/taskq.py`, run inside the dashboard) holds jobs with a priority (P0 now … P3 weekly
  background), merges duplicates, debounces roll-ups and stops at the daily AI budget. Anything that wants a job run
  enqueues it; only the queue runner starts processes (`run.py <script>`).
- **The background service** (`system/service.py`) keeps three jobs: the dashboard (always on), `sync`
  (`export.py` every 5 minutes: Anarlog, Google Meet notes, pre-meeting context) and `prep` (queues prep briefs every
  30 minutes). On Windows the task runs `service.py run <job>`, which ties the job's process tree to the task.
- **AI calls** go through `core/jobs.claude_json` (Claude Code with MCP tools, for jobs that need Gmail, Drive,
  Jira or the web) or `core/llm.run_json` (text only, the first of Gemini, Codex and Claude that works). A usage limit
  pauses that provider until the reset time it reports.
- **Upgrades** install a new version folder next to the old one, switch the `app` link, back up first, and restart
  the dashboard (it stops via the local `/api/shutdown`, so the new code takes the port).

## Tests and checks

- `tests/`: unit tests for the pure parts, no network and no AI (`python3 -X utf8 -I -m unittest discover -s tests`).
- `tools/e2e.py`: drives an installed, running copy over HTTP like the page does (setup, demo, connected meetings,
  finishing setup; or checks the running version after an upgrade). CI runs it on macOS, Linux and Windows.
- `tools/bench.py`: payload build time and size, search, MCP and endpoint timings.
