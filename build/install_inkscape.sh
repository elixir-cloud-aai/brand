#!/usr/bin/env bash
# Install the pinned Inkscape AppImage (build/release-tools.env) into a folder, check its SHA-256
# and extract it (no FUSE needed); print the path of the Inkscape command.
# Usage: build/install_inkscape.sh <folder>   (safe to re-run: a checked download is reused)
# Stdout carries only that path (callers capture it); every diagnostic goes to stderr.
set -euo pipefail
root="$(cd "$(dirname "$0")/.." && pwd)"
# shellcheck source-path=SCRIPTDIR source=release-tools.env
source "${root}/build/release-tools.env"
dir="${1:?usage: install_inkscape.sh <folder>}"
mkdir -p "${dir}"
dir="$(cd "${dir}" && pwd)"
image="${dir}/Inkscape-${INKSCAPE_VERSION}.AppImage"
# A download of an earlier run is reused only if it exists and matches the pinned SHA-256
if ! [[ -f "${image}" ]] \
    || ! echo "${INKSCAPE_APPIMAGE_SHA256}  ${image}" | sha256sum --check --quiet - > /dev/null 2>&1; then
  curl --fail --silent --show-error --location --retry 3 --output "${image}.part" \
    "${INKSCAPE_APPIMAGE_URL}" >&2
  if ! echo "${INKSCAPE_APPIMAGE_SHA256}  ${image}.part" | sha256sum --check --quiet - >&2; then
    echo "error: ${INKSCAPE_APPIMAGE_URL} doesn't match the pinned SHA-256" >&2
    rm -f "${image}.part"
    exit 1
  fi
  mv "${image}.part" "${image}"
fi
chmod +x "${image}"
rm -rf "${dir}/squashfs-root"
(cd "${dir}" && "${image}" --appimage-extract > /dev/null)
inkscape="${dir}/squashfs-root/AppRun"
version="$("${inkscape}" --version 2> /dev/null)"
case "${version}" in
  "Inkscape ${INKSCAPE_VERSION} "*) ;;
  *) echo "error: expected Inkscape ${INKSCAPE_VERSION}, got: ${version}" >&2; exit 1 ;;
esac
echo "${inkscape}"
