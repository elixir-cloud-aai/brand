#!/usr/bin/env bash
# Build the release inputs that a release attaches besides the PDFs of dist/: the brand-kit ZIP
# (the logo and icon files rendered from our own SVG masters, the brand-kit PDF of dist/, this
# README and LICENSES/) and the PNG previews of the PDFs in dist/.
#
# Usage: build/release_inputs.sh [out-dir]   (default: out/release-inputs; replaced on each run)
# Writes: elixir-on-cloud-brand-kit.zip, previews/*.png, SHA256SUMS, versions.txt, inkscape.log
#
# Tools: Inkscape 1.4 ($INKSCAPE, default inkscape; CI installs the pinned AppImage with
# build/install_inkscape.sh), ImageMagick (magick, or convert of ImageMagick 6), Poppler
# (pdfinfo, pdftocairo), Python with the project's dependencies ($PYTHON, default .venv/bin/python).
# Inkscape as a snap needs a folder inside the home directory; the paths it gets are absolute.
#
# Reads no third-party logo: EOC_OWN_LOGOS_ONLY makes build/logopaths.py fail for anything but
# our own logos, and EOC_LOGO_DIR points at an empty folder. Inkscape sees only the fonts of
# fonts/ (a fontconfig file in the work folder, out/release-work/), not the system's, and its
# default preferences, not the user's.
set -euo pipefail
root="$(cd "$(dirname "$0")/.." && pwd)"
cd "${root}"
out="${1:-out/release-inputs}"
python="${PYTHON:-.venv/bin/python}"
inkscape="${INKSCAPE:-inkscape}"
if command -v magick > /dev/null; then
  magick=(magick)
else
  magick=(convert)
fi
for tool in "${inkscape}" "${magick[0]}" pdfinfo pdftocairo "${python}"; do
  command -v "${tool}" > /dev/null || { echo "error: ${tool} not found" >&2; exit 1; }
done

rm -rf "${out}"
mkdir -p "${out}"
out="$(cd "${out}" && pwd)"
work="${root}/out/release-work"
rm -rf "${work}"
mkdir -p "${work}/no-logos" "${work}/fontconfig"

export EOC_OWN_LOGOS_ONLY=1
export EOC_LOGO_DIR="${work}/no-logos"
cat > "${work}/fontconfig/fonts.conf" << EOF
<?xml version="1.0"?>
<!DOCTYPE fontconfig SYSTEM "urn:fontconfig:fonts.dtd">
<fontconfig>
  <dir>${root}/fonts</dir>
  <cachedir>${work}/fontconfig/cache</cachedir>
</fontconfig>
EOF
export FONTCONFIG_FILE="${work}/fontconfig/fonts.conf"
# Inkscape's defaults, not the preferences of whoever runs the build
export INKSCAPE_PROFILE_DIR="${work}/inkscape-profile"

{
  "${inkscape}" --version 2> /dev/null
  "${magick[@]}" -version | head -n 1
  pdftocairo -v 2>&1 | head -n 1
  "${python}" --version
} | tee "${out}/versions.txt"

# Logo and icon files: SVGs and an Inkscape batch for the PNGs (build/exports.py), then the ICOs
"${python}" build/exports.py
"${inkscape}" --shell < out/exports.inkscape > "${out}/inkscape.log" 2>&1
missing=0
while IFS= read -r png; do
  [[ -s "${png}" ]] || { echo "error: Inkscape wrote no ${png}" >&2; missing=1; }
done < <(grep -o 'export-filename:[^;]*' out/exports.inkscape | cut -d: -f2-)
[[ "${missing}" == 0 ]] || exit 1
kit="${root}/out/brand-kit"
mkdir -p "${kit}/logos/ico"
for f in "${kit}"/logos/ico-src/*-256.png; do
  n="$(basename "${f}" -256.png)"
  "${magick[@]}" "${f}" -background none -define icon:auto-resize=256,128,64,48,32,16 "${kit}/logos/ico/${n}.ico"
done
rm -rf "${kit}/logos/ico-src"
echo "png: $(find "${kit}" -name '*.png' | wc -l)  ico: $(find "${kit}/logos/ico" -name '*.ico' | wc -l)"

# The brand-kit ZIP and the previews
"${python}" build/release_zip.py --files "${kit}" --pdf dist/elixir-on-cloud-brand-kit.pdf \
  --out "${out}/elixir-on-cloud-brand-kit.zip"
"${python}" build/previews.py "${out}/previews"
(cd "${out}" && sha256sum elixir-on-cloud-brand-kit.zip previews/*.png > SHA256SUMS)
cat "${out}/SHA256SUMS"
