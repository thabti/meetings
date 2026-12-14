#!/bin/sh
# notify.sh "message" ["title"]  -> macOS notification with the Meetings icon (falls back to osascript)
APP="$HOME/Library/Application Support/meeting-notes-export/notifier/Meetings.app/Contents/MacOS/Meetings"
if [ -x "$APP" ]; then "$APP" "$1" "${2:-Meetings}" >/dev/null 2>&1 &
else osascript -e "display notification \"$1\" with title \"${2:-Meetings}\""; fi
