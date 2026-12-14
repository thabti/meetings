---
name: meetings
description: Use the local "meetings" MCP server (the user's meeting dashboard) to answer questions about their meetings, action items, weekly status, related emails/docs and calendar — e.g. "what did we decide about X", "what do I owe this week", "prep me for my next meeting", "mark that action done", "refresh my notes".
---

# Meetings

The `meetings` MCP server exposes the user's meeting dashboard (Anarlog + Google Meet notes, Claude summaries,
email/Drive context, Anarlog calendar). Dashboard: http://meeting.local:8765

Tools: `list_meetings`, `search_meetings`, `get_meeting`, `list_actions`, `set_action_done`, `weekly_summary`,
`calendar`, `refresh`.

How to use:
- Status / "what's going on": `weekly_summary` (workstreams with on_track/at_risk/blocked, decisions, risks, needs_me).
- "What do I owe": `list_actions` (mine=true). Group answers by workstream.
- A specific topic: `search_meetings`, then `get_meeting` for the top hits; cite meeting title + date.
- Meeting prep: `calendar` for the upcoming event, then `search_meetings` on its title/attendees for last time's
  summary and open actions; include open asks from `email_and_drive_context`.
- Only call `set_action_done` when the user clearly says an item is done; use the exact `key`.
- `refresh` starts a background sync (takes minutes); tell the user it is running.
- Include links (Gmail thread URLs, Drive docs, dashboard_url) so the user can click through.
- Use names, not pronouns, for people unless their pronouns are known.
