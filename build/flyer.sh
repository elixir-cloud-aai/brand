#!/usr/bin/env bash
# Build every flyer output in one run: SVGs, front/back PDF and PNG (200 dpi), flyer-a5.pdf.
# Usage: build/flyer.sh   (Inkscape is a snap: run outside the sandbox)
set -euo pipefail
cd "$(dirname "$0")/.."
.venv/bin/python build/flyer.py
build/render.sh flyer-front 200
build/render.sh flyer-back 200
pdfunite out/flyer-front.pdf out/flyer-back.pdf out/flyer-a5.pdf
