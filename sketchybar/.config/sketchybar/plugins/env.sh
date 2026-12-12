#!/bin/bash
# Homebrew services and Dinky hooks do not inherit an interactive shell's PATH.
export PATH="/opt/homebrew/bin:/usr/local/bin:/usr/bin:/bin:/usr/sbin:/sbin${PATH:+:$PATH}"

# Monochrome palettes. Keep the existing accent names for the status plugins.
APPEARANCE=$(defaults read -g AppleInterfaceStyle 2>/dev/null || true)
BASE=0xcc000000
PANEL=0xcc000000
TEXT=0xffffffff
MUTED=0x99ffffff
SURFACE=0x33ffffff
MAUVE=0xffffffff
LAVENDER=0xffffffff
GREEN=0xffffffff
RED=0xffffffff

if [[ "$APPEARANCE" != Dark ]]; then
  BASE=0xf5f2f2f2
  PANEL=0xe6e6e6e6
  TEXT=0xff191919
  MUTED=0x99191919
  SURFACE=0x33191919
  MAUVE=$TEXT
  LAVENDER=$TEXT
  GREEN=$TEXT
  RED=$TEXT
fi
