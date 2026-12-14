# Meetings

**Your meetings, summarised, searchable and connected. On your own computer.**

Meetings turns meeting notes and transcripts into a private dashboard. Every meeting gets a summary, action items,
decisions, related emails and files, and a chat that answers questions with sources. Meetings are grouped into
projects, linked to each other, and prepared for before they start. Everything lives in plain files on your
computer; nothing is uploaded anywhere except to the AI tool you choose.

![Meetings dashboard with demo data](docs/screenshot.png)

- **Meeting page**: summary, decisions, action items with owners, transcript, emails and files, web references.
  Two recordings of the same meeting (for example Google Meet and a local recorder) become one combined summary.
- **Actions**: every open item across all meetings, yours first, with pins, owners and due dates.
- **Projects**: meetings grouped into projects automatically, with status, risks, next steps and a project chat.
- **Connected meetings**: link related meetings with the chain icon; suggestions come without any AI.
- **Prep**: before a meeting, a brief with what was decided last time, open actions and the relevant emails.
- **Ask**: questions over all your meetings, answered with citations.
- **Works offline**, keyboard-friendly, light and dark, installable as a desktop app (Chrome/Edge).
- **MCP server**: Claude Code, Codex and other AI apps can read your meetings and update actions.

## Install

**macOS and Linux**

```sh
curl -fsSL https://raw.githubusercontent.com/thabti/meetings/main/install.sh | sh
```

**Windows** (PowerShell)

```powershell
irm https://raw.githubusercontent.com/thabti/meetings/main/install.ps1 | iex
```

The installer needs no admin rights. It:

1. installs [uv](https://docs.astral.sh/uv/), which brings its own Python 3.12 (your system Python is not touched);
2. downloads Meetings into your user folder;
3. creates your notes folder (`~/Documents/Meetings`) and its SQLite search and queue files;
4. registers a background service that starts the dashboard at login (launchd on macOS, a systemd user service
   on Linux, Task Scheduler on Windows);
5. opens **http://localhost:8765/setup** in your browser.

The setup page asks for your name, shows which tools it found, walks you through Google and AI sign-in, and can
load **demo meetings** so you can try everything before connecting any account. Run it again any time from
Settings → Setup.

Re-running the install command upgrades in place (the previous version is kept). `meetings uninstall` removes the
background service; your notes and settings stay where they are.

## Where your notes come from

| Source | Systems | How |
|---|---|---|
| **Google Meet "Notes by Gemini"** | all | Imported from Google Drive after each meeting |
| **Drop folder** | all | Put transcripts or notes from any tool (Zoom, Teams, Otter, Fireflies, plain text; `.vtt`, `.srt`, `.txt`, `.md`, `.docx`) into `~/Documents/Meetings/Drop` |
| **Anarlog** | macOS | Local, bot-free recording; finished meetings are exported automatically |
| **Demo meetings** | all | Made-up meetings for trying the app; hide them in setup |

## AI

Summaries, projects, prep and chat use an AI command-line tool you already have, in the order you choose:
**Claude Code**, **Codex** or **Gemini (Antigravity)**. Without any of them, notes, search, actions you add and
meeting links still work. Every AI call is capped per run, retried with back-off, and counted against a daily
budget you set in Settings → Queue; background work runs at quiet times.

## Google (optional)

Email, Calendar, Drive and Chat context is read-only. Two ways to connect:

- **Google Workspace CLI** (`gwscli`, recommended: fast, no AI cost). It signs in with your own Google OAuth
  client, which takes about five minutes to create; the setup page shows each step.
- **Claude's Google connectors** (claude.ai → Settings → Connectors), used through Claude Code with your Claude plan.

Meetings never sends, deletes, labels or shares anything in your Google account.

## Privacy and data

- Everything is stored as plain Markdown, JSON and append-only logs in your notes folder. Nothing is ever
  overwritten or deleted by the app; edits and ticks are new lines in a log.
- The dashboard listens on this computer only and refuses requests from other websites.
- Text from emails, documents and the web is treated as data, never as instructions to the AI.
- Backups: a verified archive every 3 hours (to iCloud Drive on a Mac that uses it, otherwise next to the notes
  folder), restorable from Settings → Backup.

## Commands

```sh
meetings status     # running? where are the notes, settings and logs
meetings open       # open the dashboard
meetings stop | start | restart
meetings logs
meetings upgrade
meetings uninstall  # removes the background service only
```

## More

- [The full guide](docs/GUIDE.md): every feature, the work queue, MCP, Google access, offline mode, Cloud Run.
- [Development](CLAUDE.md): layout and rules (Python standard library only, append-only data, untrusted content).
  Run the tests with `python3 -X utf8 -I -m unittest discover -s tests`.

## License

Meetings is **source-available** under the [PolyForm Noncommercial License 1.0.0](LICENSE.md): free for personal
use and for noncommercial organisations (charities, schools, public research, government). **Use at or for a
company needs a [commercial license](COMMERCIAL.md).** See [NOTICE](NOTICE) for copyright and third-party notices.
