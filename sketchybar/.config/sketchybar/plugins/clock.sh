#!/bin/bash
set -euo pipefail
source "${CONFIG_DIR:-$HOME/.config/sketchybar}/plugins/env.sh"
item="${NAME:-clock}"
format='+%a %d %b  %H:%M'
[[ "$item" == clock.compact ]] && format='+%H:%M'
sketchybar --set "$item" label="$(date "$format")"
