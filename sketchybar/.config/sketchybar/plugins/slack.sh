#!/bin/bash
set -euo pipefail
source "${CONFIG_DIR:-$HOME/.config/sketchybar}/plugins/env.sh"

if [[ "${1:-}" == --focus ]]; then
  exec osascript <<'APPLESCRIPT'
if application "Google Chrome" is running then
  tell application "Google Chrome"
    repeat with browserWindow in windows
      set tabIndex to 0
      repeat with browserTab in tabs of browserWindow
        set tabIndex to tabIndex + 1
        if URL of browserTab starts with "https://app.slack.com/" then
          set active tab index of browserWindow to tabIndex
          set minimized of browserWindow to false
          set index of browserWindow to 1
          activate
          return
        end if
      end repeat
    end repeat
  end tell
end if
do shell script "/usr/bin/open -a 'Google Chrome' 'https://app.slack.com/client'"
APPLESCRIPT
fi

# Resolve the plugin's Stow symlink to find the bridge's badge and heartbeat.
badge=$(python3 - "${BASH_SOURCE[0]}" <<'PY'
from pathlib import Path
import json, re, sys, time
try:
    root = Path(sys.argv[1]).resolve().parents[4]
    data = json.loads((root / 'browser/extensions/.local/slack-status.json').read_text())
    age = time.time() - data['updated_at']
    badge = data['badge']
    if 0 <= age < 20 and data['tabs'] > 0 and re.fullmatch(r'(?:|•|[1-9][0-9]{0,8})', badge):
        print(badge)
except (OSError, ValueError, KeyError, TypeError):
    pass
PY
)

case "$badge" in
  ''|0) sketchybar --set slack drawing=off label='' ;;
  # Draw unread dots as a circle so font glyph bounds cannot clip them.
  '•'|'·'|'●')
    sketchybar --set slack drawing=on label='' label.width=8 \
      label.background.drawing=on label.background.color="$MAUVE" \
      label.background.height=8 label.background.corner_radius=4
    ;;
  *)
    sketchybar --set slack drawing=on label="$badge" label.width=dynamic \
      label.background.drawing=off
    ;;
esac
