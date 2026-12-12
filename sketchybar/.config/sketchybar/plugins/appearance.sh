#!/bin/bash
set -euo pipefail
palette="${CONFIG_DIR:-$HOME/.config/sketchybar}/plugins/env.sh"
source "$palette"

if [[ "${SENDER:-}" == mouse.clicked && "${BUTTON:-left}" == left ]]; then
  osascript -e 'tell application "System Events" to tell appearance preferences to set dark mode to not (dark mode)'
  source "$palette"
fi

# Rebuild item defaults and popup colors together. The startup update sees the
# new bar color and leaves the new configuration in place.
if bar_color=$(sketchybar --query bar | jq -er '.color') && [[ "$bar_color" != "$PANEL" ]]; then
  exec sketchybar --reload
fi

if [[ "$APPEARANCE" == Dark ]]; then
  icon=''
  label=Dark
else
  icon=''
  label=Light
fi

sketchybar --set appearance icon="$icon" icon.color="$TEXT" label="$label"
