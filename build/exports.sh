#!/usr/bin/env bash
# Brand-kit file exports: SVGs (exports.py), PNGs (one Inkscape batch), ICOs (ImageMagick).
# Usage: build/exports.sh   (Inkscape is a snap: run outside the sandbox)
# Writes out/brand-kit-files.zip and out/elixir-on-cloud-brand-kit.zip
# Needs out/brand-kit.pdf (brandkit.py, render.sh, pdfunite). Python: $PYTHON (default .venv/bin/python)
set -euo pipefail
cd "$(dirname "$0")/.."
"${PYTHON:-.venv/bin/python}" build/exports.py
inkscape --shell < out/exports.inkscape > out/exports.log 2>&1
cd out/brand-kit/logos
mkdir -p ico
for f in ico-src/*-256.png; do
  n=$(basename "$f" -256.png)
  magick "$f" -background none -define icon:auto-resize=256,128,64,48,32,16 "ico/$n.ico"
done
rm -rf ico-src
echo "png: $(find .. -name '*.png' | wc -l)  ico: $(ls ico | wc -l)"
# The logo and icon files (a release commits them as dist/brand-kit-files.zip), then the
# brand-kit ZIP: overview PDF + guide (the repository README) + licences + those files, packaged
# by release_zip.py as the release workflow packages it from dist/
cd ..
rm -f ../brand-kit-files.zip
zip -qrX ../brand-kit-files.zip logos icons
echo "files: out/brand-kit-files.zip"
cd ../..
"${PYTHON:-.venv/bin/python}" build/release_zip.py \
  --files out/brand-kit-files.zip --pdf out/brand-kit.pdf --out out/elixir-on-cloud-brand-kit.zip
