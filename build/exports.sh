#!/usr/bin/env bash
# Brand-kit file exports: SVGs (exports.py), PNGs (one Inkscape batch), ICOs (ImageMagick).
# Usage: build/exports.sh   (Inkscape is a snap: run outside the sandbox)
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
# Package: overview PDF + guide (the repository README) + all logo and icon files
cd ..
cp ../brand-kit.pdf elixir-on-cloud-brand-kit.pdf
cp ../../README.md README.md
cp -r ../../LICENSES LICENSES
rm -f ../elixir-on-cloud-brand-kit.zip
zip -qr ../elixir-on-cloud-brand-kit.zip elixir-on-cloud-brand-kit.pdf README.md LICENSES logos icons
rm -r elixir-on-cloud-brand-kit.pdf README.md LICENSES
echo "zip: out/elixir-on-cloud-brand-kit.zip"
