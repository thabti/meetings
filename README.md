<div align="center">

<img src="brand/icon-1024.png" width="96" alt="Meetings logo">

# Meetings

### Every meeting, remembered. On your own computer.

Summaries, action items, decisions and projects from all your meetings, in one private dashboard.<br>
No bot joins your calls. No new subscription. Your notes never leave your machine.

**macOS · Linux · Windows** &nbsp;·&nbsp; free for personal use &nbsp;·&nbsp; [install in one line](#-install-in-one-line)

<img src="docs/screenshots/home.png" alt="The Home page: what needs you this week, today's meetings and your actions" width="100%">

</div>

---

## 🤔 Why Meetings

You spend hours a week in meetings. The decisions, promises and "I'll send that over" moments scatter across
Google Docs, recorder apps, email threads and your memory. A week later nobody can say who agreed to what.

Meetings collects every meeting into **one place you can trust**:

- 🧠 **It remembers for you.** What was decided, who owes what, what is still open, across every meeting.
- 🔗 **It connects the dots.** Meetings link to each other, to projects, to the emails and documents around them.
- 🗓️ **It prepares you.** Before a meeting you get a brief: what happened last time, open actions, what to read.
- 🔒 **It stays yours.** Plain files on your computer. The AI that writes the summaries is the one you already use.

## ✨ What you get

| | |
|---|---|
| 📝 **Meeting pages** | A clear summary, decisions, action items with owners, the transcript, related emails and files. Two recordings of the same call (say Google Meet and a local recorder) are merged into one best-of summary. |
| ✅ **One action list** | Every open item from every meeting, yours first. Pin, reassign, tick off; ticking a duplicate ticks them all. |
| 📁 **Projects, automatically** | Meetings are grouped into projects with status, risks, next steps and a project-level chat. Create your own project and Meetings pulls in the right meetings, emails and chats. |
| 🔗 **Connected meetings** | Click the chain icon to link related meetings. Suggestions come instantly, explained ("same people · same Jira issue"), and the linked context flows into chat and prep. |
| 🗓️ **Prep briefs** | Before each meeting: last time's decisions, open actions, the relevant emails and docs. |
| 💬 **Ask anything** | "What did we decide about the cutover?" Answers come with citations to the exact meeting. |
| 📥 **Any recorder** | Google Meet notes by Gemini, a drop folder for Zoom, Teams, Otter or Fireflies exports, and Anarlog on macOS. |
| 🤖 **Works with your AI** | Claude Code, Codex or Gemini, in the order you choose, with a daily budget so costs never surprise you. |
| 🔌 **Talks to your AI apps** | A built-in MCP server: ask Claude Code or Codex about your meetings, or have them tick off actions. |
| 📴 **Offline-first** | Opens instantly, works without internet, queues changes until you're back. Installable as a desktop app. |
| 💾 **Safe by design** | Append-only: nothing is ever overwritten or deleted. Automatic verified backups. |

## 📸 A closer look

<table>
<tr>
<td width="50%"><img src="docs/screenshots/meeting.png" alt="A meeting page with summary, decisions and connected meetings"><br><b>📝 A meeting</b>: summary, decisions, connected meetings and a chat on the side.</td>
<td width="50%"><img src="docs/screenshots/connect.png" alt="The Connect picker suggesting related meetings"><br><b>🔗 Connect meetings</b>: several suggestions at once, each with the reason.</td>
</tr>
<tr>
<td><img src="docs/screenshots/actions.png" alt="The Actions page grouped by workstream"><br><b>✅ Actions</b>: everything you owe, grouped by project.</td>
<td><img src="docs/screenshots/project.png" alt="A project page with status, next steps and risks"><br><b>📁 A project</b>: where it stands, next steps, risks and its meetings.</td>
</tr>
</table>

## 🆚 How it compares

| | Cloud AI note-takers | **Meetings** |
|---|---|---|
| A bot joins your calls | Usually | **Never** |
| Where your notes live | Their servers | **Your computer, as plain files** |
| Extra subscription | Per seat, per month | **None: uses the AI you already have** |
| Works with any recorder | Their own | **Google Meet, Zoom, Teams, Otter, Fireflies, plain text** |
| Projects, decisions, links across meetings | Rarely | **Built in** |
| Your AI tools can use it (MCP) | Rarely | **Built in** |
| Works offline | Rarely | **Yes** |

## 🚀 Install in one line

**macOS and Linux**

```sh
curl -fsSL https://raw.githubusercontent.com/thabti/meetings/main/install.sh | sh
```

**Windows** (PowerShell)

```powershell
irm https://raw.githubusercontent.com/thabti/meetings/main/install.ps1 | iex
```

That's it. No admin rights, no Docker, no database server. The installer:

1. 🐍 fetches its own Python 3.12 (via [uv](https://docs.astral.sh/uv/)), leaving your system untouched;
2. 📦 installs Meetings in your user folder and creates `~/Documents/Meetings` (search and queues use built-in SQLite);
3. ⚙️ starts it in the background at login (launchd, systemd or Task Scheduler);
4. 🌐 opens the setup page in your browser.

Run the same command again to upgrade; the previous version is kept.

## 🧭 Guided setup

<img src="docs/screenshots/setup-signin.png" alt="The setup page: each AI tool with its install command, sign-in status and a Sign in button" width="100%">

The setup page walks you through everything, from the browser, in a few minutes:

- 👤 **You**: your name (so Meetings knows which actions are yours) and where your notes live.
- 📥 **Sources**: Google Meet notes, the drop folder, Anarlog, or 🎭 **demo meetings** to try it before connecting anything.
- 🔐 **Google**: install the Google Workspace CLI, upload your OAuth client file and sign in, all from the page.
  Or use Claude's Google connectors instead. Access is always read-only.
- 🤖 **AI**: see which of Claude Code, Codex and Gemini are installed and signed in. **Sign in** runs the tool's own
  login for you and opens the right page; install commands for your system are one click to copy.

Change any of it later under Settings → Setup.

## 🔒 Privacy, by design

- 🏠 Everything is plain Markdown and JSON in your notes folder. Open it, back it up, grep it, take it with you.
- ✍️ Nothing is ever overwritten or deleted: edits and ticks are new lines in a log.
- 🖥️ The dashboard listens on your computer only and refuses requests from other websites.
- 🛡️ Text from emails, documents and the web is treated as data, never as instructions to the AI.
- 📧 Google access is read-only: Meetings never sends, deletes, labels or shares anything.
- 🎭 Background AI jobs skip demo meetings, so trying the demo costs nothing.

## ⌨️ Everyday commands

```sh
meetings status     # running? where are the notes, settings and logs
meetings open       # open the dashboard
meetings stop | start | restart
meetings upgrade
meetings uninstall  # removes the background service; your notes stay
```

## 📚 Learn more

- 📖 [The full guide](docs/GUIDE.md): every feature, the work queue and AI budget, MCP, Google access, offline mode, Cloud Run.
- 🛠️ [For developers](CLAUDE.md): layout and rules (Python standard library only, append-only data, untrusted content).
  Tests: `python3 -X utf8 -I -m unittest discover -s tests`.

## 💼 License

Meetings is **source-available** under the [PolyForm Noncommercial License 1.0.0](LICENSE.md).

- 🙂 **Free** for personal use, side projects and learning, and for noncommercial organisations (charities, schools,
  public research, government).
- 🏢 **Using it at or for a company?** That needs a [commercial license](COMMERCIAL.md), even for one person at work.

See [NOTICE](NOTICE) for copyright and third-party notices.
