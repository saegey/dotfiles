#!/bin/bash

set -euo pipefail

SCRIPTDIR=$(cd "$(dirname "$0")" && pwd)

usage() {
  echo 'Usage: ./bootstrap.sh [--apply] [--packages name ...]'
  echo 'Defaults to a preview. --packages limits Stow to the named packages.'
  echo 'Package setup is separate; this command never runs a package manager.'
}

apply=false
selected=false
packages=()
while (( $# )); do
  case "$1" in
    --apply) apply=true ;;
    --packages)
      if [[ $selected == true ]]; then
        echo '--packages may only be specified once' >&2
        exit 2
      fi
      selected=true
      ;;
    --help|-h) usage; exit 0 ;;
    --*) echo "Unknown option: $1" >&2; usage >&2; exit 2 ;;
    *)
      if [[ $selected != true ]]; then
        echo "Unexpected package: $1 (use --packages first)" >&2
        usage >&2
        exit 2
      fi
      packages+=("$1")
      ;;
  esac
  shift
done

if ! command -v stow >/dev/null 2>&1; then
  echo 'GNU Stow is required (on Omarchy: omarchy pkg add stow).' >&2
  exit 1
fi

if [[ $selected == true ]]; then
  if (( ${#packages[@]} == 0 )); then
    echo '--packages needs at least one package name' >&2
    exit 2
  fi
else
  # Opt in to Bash, SSH, Git, tools, and Ghostty only after reviewing
  # each machine's existing config. In particular, keep Omarchy's defaults.
  packages=(zsh npm hunk gh-dash)
  if [[ $(uname -s) == Darwin ]]; then
    packages+=(aerospace hammerspoon)
  fi
fi

for package in "${packages[@]}"; do
  case "$package" in
    zsh|bash|git|npm|starship|ghostty|hunk|gh-dash|zed|micro|tools|ssh|claude|ttt|btop|ghzinga|herdr|herdr-app) ;;
    aerospace|dinky|hammerspoon|karabiner|sketchybar|smb-archive|ollama)
      if [[ $(uname -s) != Darwin ]]; then
        echo "$package is only available on macOS" >&2
        exit 2
      fi
      ;;
    *) echo "Unknown package: $package" >&2; exit 2 ;;
  esac
done

cd "${SCRIPTDIR}"
echo "Packages: ${packages[*]}"
stow_args=(--no-folding --ignore='(^|/)__pycache__(/|$)' --ignore='\.py[cod]$'
  --ignore='^\.config/mise/(mise\.lock$|locks(/|$))')
for package in "${packages[@]}"; do
  if [[ "$package" == herdr && -f "$SCRIPTDIR/themes/.local/selection.json" &&
        -f "$HOME/.config/herdr/config.toml" && ! -L "$HOME/.config/herdr/config.toml" ]]; then
    # desktop-theme deliberately detaches this config from Stow so palette
    # switches stay machine-local. Keep managing the rest of the package.
    stow_args+=(--ignore='^\.config/herdr/config\.toml$')
    echo 'Preserving machine-local Herdr config; merge future template changes manually.'
  fi
done
# Always check all requested packages before linking any of them.
# No --adopt/--override: pre-existing files must be handled explicitly.
stow "${stow_args[@]}" --simulate --verbose --target="${HOME}" "${packages[@]}"
if [[ $apply == true ]]; then
  stow "${stow_args[@]}" --target="${HOME}" "${packages[@]}"
  for package in "${packages[@]}"; do
    if [[ "$package" == herdr-app ]]; then
      python3 "$SCRIPTDIR/scripts/sync-herdr-app-mods"
    fi
  done
  echo 'Links installed. Package installation, shell changes and Git/SSH credentials are manual.'
else
  echo 'Preview only; rerun with --apply to install the listed links.'
fi
