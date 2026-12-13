#!/usr/bin/env bash
# Render every out/deck-assets/*.svg to a transparent PNG at 300 dpi of its size (Inkscape snap:
# absolute paths, run outside the sandbox). Usage: build/deck_assets.sh [name ...]
set -euo pipefail
dir="$(cd "$(dirname "$0")/../out/deck-assets" && pwd)"
if [ $# -gt 0 ]; then files=(); for n in "$@"; do files+=("$dir/$n.svg"); done
else files=("$dir"/*.svg); fi
inkscape --export-type=png --export-dpi=300 --export-background-opacity=0 --export-area-page \
  "${files[@]}" 2>&1 | grep -v -i -E 'warning|^$' || true
ls "$dir"/*.png | wc -l
