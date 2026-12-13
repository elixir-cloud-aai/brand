#!/usr/bin/env bash
# Render out/<name>.svg to PDF (vector, fonts embedded) and a PNG preview.
# Usage: build/render.sh <name> [preview-dpi]   (runs Inkscape, a snap: absolute paths only)
set -euo pipefail
out="$(cd "$(dirname "$0")/../out" && pwd)"
name="$1"; dpi="${2:-150}"
inkscape "$out/$name.svg" --export-type=pdf --export-filename="$out/$name.pdf" 2>&1 | grep -v -i -E 'warning|^$' || true
inkscape "$out/$name.svg" --export-type=png --export-dpi="$dpi" --export-filename="$out/$name.png" 2>&1 | grep -v -i -E 'warning|^$' || true
ls -la "$out/$name.pdf" "$out/$name.png"
