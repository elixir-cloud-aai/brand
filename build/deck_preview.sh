#!/usr/bin/env bash
# Render out/elixir-on-cloud-deck.pptx to PDF (LibreOffice snap, outside the sandbox) and one PNG per
# slide plus a contact sheet into out/deck-preview/. Usage: build/deck_preview.sh [dpi]
set -euo pipefail
d="$(cd "$(dirname "$0")/.." && pwd)"
out="$d/out/deck-preview"; mkdir -p "$out"; rm -f "$out"/slide-*.png
/snap/bin/libreoffice --headless --convert-to pdf --outdir "$out" "$d/out/elixir-on-cloud-deck.pptx" >/dev/null 2>&1
pdftoppm -r "${1:-100}" -png "$out/elixir-on-cloud-deck.pdf" "$out/slide"
ls "$out"
