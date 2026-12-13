#!/usr/bin/env bash
# Measure the drawn area of every SVG logo in build/logos.toml (as fractions of its page) into
# build/bbox.tsv, keyed by the logical key. Needs the logo folder (EOC_LOGO_DIR), Inkscape and
# ImageMagick. Python: $PYTHON (default .venv/bin/python)
set -uo pipefail
cd "$(dirname "$0")/.."
tmp="$PWD/out/bbox"
mkdir -p "$tmp"
: > build/bbox.tsv
"${PYTHON:-.venv/bin/python}" build/logopaths.py list svg | while IFS=$'\t' read -r rel f; do
  png="$tmp/$(echo "$rel" | tr '/' '_').png"
  inkscape "$f" --export-type=png --export-area-page --export-width=1600 --export-filename="$png" >/dev/null 2>&1
  [ -f "$png" ] || { echo "FAIL $rel"; continue; }
  read -r W H < <(magick identify -format '%w %h' "$png")
  bb=$(magick "$png" -alpha extract -threshold 1% -format '%@' info: 2>/dev/null)
  printf '%s\t%s\t%s\t%s\n' "$rel" "$W" "$H" "$bb" >> build/bbox.tsv
done
wc -l build/bbox.tsv
