#!/usr/bin/env bash
# Installs orbit-fetch and makes it the greeting when a new zsh/bash opens.
# Run from a clone of the repo, or through setup.sh.
set -euo pipefail

SRC="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
SHARE="${XDG_DATA_HOME:-$HOME/.local/share}/orbit-fetch"
BIN="$HOME/.local/bin"
MARK="# orbit-fetch"
STAMP="$(date +%Y%m%d-%H%M%S)"

command -v fastfetch >/dev/null 2>&1 || {
  echo "fastfetch isn't installed. On Arch: sudo pacman -S fastfetch"; exit 1; }

mkdir -p "$SHARE/planets" "$BIN"
cp -f "$SRC"/planets/*.png "$SHARE/planets/"
cp -f "$SRC/fastfetch.jsonc" "$SHARE/fastfetch.jsonc"
install -m 755 "$SRC/orbit-fetch" "$BIN/orbit-fetch"
echo "Installed orbit-fetch to $BIN and $(ls "$SHARE/planets" | wc -l) planets to $SHARE/planets"

hook_rc() {
  local rc="$1"
  [ -f "$rc" ] || return 0
  if grep -q "^$MARK" "$rc"; then echo "$rc already runs orbit-fetch"; return 0; fi
  cp "$rc" "$rc.orbit-fetch-backup-$STAMP"
  # Turn off whatever greeting was there (KoolDots runs pokemon-colorscripts | fastfetch).
  # Lines are commented out, not deleted, and tagged so uninstall.sh can put them back.
  sed -i -E \
    -e "/^[[:space:]]*[^#]*pokemon-colorscripts/ s/^/#orbit-fetch-off# /" \
    -e "/^[[:space:]]*fastfetch([[:space:]]|$)/ s/^/#orbit-fetch-off# /" \
    "$rc"
  printf '\n%s: pixel planet + system info when a terminal opens\n[[ $- == *i* ]] && [ -x "$HOME/.local/bin/orbit-fetch" ] && "$HOME/.local/bin/orbit-fetch"\n' \
    "$MARK" >> "$rc"
  echo "Hooked $rc (backup: $rc.orbit-fetch-backup-$STAMP)"
  if grep -q '^#orbit-fetch-off# ' "$rc"; then
    echo "  turned off:"; grep '^#orbit-fetch-off# ' "$rc" | sed 's/^#orbit-fetch-off# /    /'
  fi
}
hook_rc "$HOME/.zshrc"
hook_rc "$HOME/.bashrc"

echo
echo "Done. Open a new kitty window to see a planet."
echo "Try one by name: orbit-fetch saturn   (orbit-fetch --list shows them all)"
