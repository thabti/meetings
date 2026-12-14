#!/bin/sh
# Meetings uninstaller for macOS and Linux: unregisters the background jobs. It deletes nothing: your notes, the app
# folder, the logs and the `meetings` command stay, and their paths are printed so you can delete them yourself.
#   sh uninstall.sh [--dry-run]
set -eu
case "$(uname -s)" in
  Darwin) DEF_HOME="$HOME/Library/Application Support/Meetings" ;;
  *) DEF_HOME="${XDG_DATA_HOME:-$HOME/.local/share}/meetings" ;;
esac
APP_HOME="${MEETINGS_HOME:-$DEF_HOME}"
PY="$APP_HOME/python"
[ -x "$PY" ] || PY=$(command -v python3 || true)
[ -n "$PY" ] || { echo "error: no Python found to run $APP_HOME/app/service.py" >&2; exit 1; }
SVC="$APP_HOME/app/service.py"
[ -f "$SVC" ] || SVC="$(cd "$(dirname "$0")" && pwd)/service.py"
[ -f "$SVC" ] || { echo "error: service.py not found in $APP_HOME/app" >&2; exit 1; }
"$PY" -X utf8 -I "$SVC" uninstall "$@" </dev/null
echo "  command   $HOME/.local/bin/meetings"
echo "Nothing was deleted. To remove everything yourself (check the paths first):"
echo "  rm -r \"$APP_HOME\"   and   rm \"$HOME/.local/bin/meetings\"   (your notes folder is separate, see above)"
