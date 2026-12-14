#!/bin/sh
# One-time setup so the dashboard is at http://meeting.local (no port).
# Run with: sudo sh "~/Library/Application Support/meeting-notes-export/port80/install.sh"
set -e
SRC="$(cd "$(dirname "$0")" && pwd)"
DEST="/Library/Application Support/meeting-dashboard"
PLIST=/Library/LaunchDaemons/com.user.meeting-port80.plist

[ "$(id -u)" = 0 ] || { echo "Run with sudo"; exit 1; }
if [ -e "$PLIST" ]; then echo "Already installed ($PLIST). Nothing changed."; exit 0; fi

mkdir -p "$DEST"
cp -n "$SRC/port80-relay.py" "$DEST/port80-relay.py"
chown -R root:wheel "$DEST"; chmod 755 "$DEST"; chmod 644 "$DEST/port80-relay.py"

cat > "$PLIST" <<'EOF'
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0"><dict>
  <key>Label</key><string>com.user.meeting-port80</string>
  <key>ProgramArguments</key><array>
    <string>/opt/homebrew/bin/python3</string><string>-I</string><string>-B</string>
    <string>/Library/Application Support/meeting-dashboard/port80-relay.py</string>
  </array>
  <key>UserName</key><string>nobody</string>
  <key>GroupName</key><string>nobody</string>
  <key>Sockets</key><dict>
    <key>Listener</key><array>
      <dict><key>SockNodeName</key><string>127.0.0.1</string><key>SockServiceName</key><string>80</string></dict>
      <dict><key>SockNodeName</key><string>::1</string><key>SockServiceName</key><string>80</string><key>SockFamily</key><string>IPv6</string></dict>
    </array>
  </dict>
  <key>StandardErrorPath</key><string>/var/log/meeting-port80.log</string>
</dict></plist>
EOF
chown root:wheel "$PLIST"; chmod 644 "$PLIST"
launchctl bootstrap system "$PLIST"
echo "Done. Open http://meeting.local"
