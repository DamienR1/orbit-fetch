#!/usr/bin/env bash
# One-command install / update:
#   curl -fsSL https://raw.githubusercontent.com/DamienR1/orbit-fetch/main/setup.sh | bash
set -euo pipefail
DIR="${XDG_DATA_HOME:-$HOME/.local/share}/orbit-fetch-src"
if [ -d "$DIR/.git" ]; then
  git -C "$DIR" pull --ff-only
else
  rm -rf "$DIR"
  git clone --depth 1 https://github.com/DamienR1/orbit-fetch "$DIR"
fi
bash "$DIR/install.sh"
