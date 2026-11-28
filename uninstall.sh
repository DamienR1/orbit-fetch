#!/usr/bin/env bash
# Removes orbit-fetch and brings back whatever greeting it turned off.
set -euo pipefail

for rc in "$HOME/.zshrc" "$HOME/.bashrc"; do
  [ -f "$rc" ] || continue
  grep -q -e '^# orbit-fetch' -e '^#orbit-fetch-off# ' "$rc" || continue
  cp "$rc" "$rc.orbit-fetch-uninstall-$(date +%Y%m%d-%H%M%S)"
  # drop our two lines (+ the blank line before them), restore commented-out lines
  awk '
    /^# orbit-fetch/ { skip=1; next }
    skip==1 && /orbit-fetch/ { skip=0; next }
    { skip=0; print }
  ' "$rc" | sed -e 's/^#orbit-fetch-off# //' > "$rc.tmp"
  # remove a trailing blank line left behind
  sed -i -e '${/^$/d;}' "$rc.tmp"
  mv "$rc.tmp" "$rc"
  echo "Restored $rc"
done

rm -f "$HOME/.local/bin/orbit-fetch"
rm -rf "${XDG_DATA_HOME:-$HOME/.local/share}/orbit-fetch"
echo "orbit-fetch removed."
