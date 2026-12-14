#!/usr/bin/env bash
# Install ImageMagick and Poppler at the package versions pinned in build/release-tools.env, from
# the Ubuntu snapshot archive at the snapshot named there (https://snapshot.ubuntu.com/: a source
# with a "Snapshot:" field reads the archive as it was then), on the Ubuntu release named there.
# Only that source is used, not the machine's other sources. Prints the installed versions.
# Usage: build/install_apt_tools.sh   (uses sudo; safe to re-run: installs nothing if the pinned
# versions are installed)
set -euo pipefail
root="$(cd "$(dirname "$0")/.." && pwd)"
# shellcheck source-path=SCRIPTDIR source=release-tools.env
source "${root}/build/release-tools.env"
# shellcheck source=/dev/null
. /etc/os-release
if [[ "${VERSION_CODENAME:-}" != "${UBUNTU_SUITE}" ]]; then
  echo "error: the pinned packages are for Ubuntu ${UBUNTU_SUITE}, this is ${VERSION_CODENAME:-unknown}" >&2
  exit 1
fi

installed() {
  local p
  for p in "${APT_PACKAGES[@]}"; do
    [[ "$(dpkg-query -W -f='${Version}' "${p%%=*}" 2> /dev/null)" == "${p#*=}" ]] || return 1
  done
}

if ! installed; then
  sources="$(mktemp -d)"
  for suites in "http://archive.ubuntu.com/ubuntu ${UBUNTU_SUITE} ${UBUNTU_SUITE}-updates" \
                "http://security.ubuntu.com/ubuntu ${UBUNTU_SUITE}-security"; do
    read -r uri suite_list <<< "${suites}"
    printf 'Types: deb\nURIs: %s\nSuites: %s\nComponents: main universe\nSigned-By: %s\nSnapshot: %s\n\n' \
      "${uri}" "${suite_list}" /usr/share/keyrings/ubuntu-archive-keyring.gpg "${UBUNTU_SNAPSHOT}"
  done > "${sources}/ubuntu-snapshot.sources"
  chmod -R a+rX "${sources}"
  opts=(-o Dir::Etc::SourceList=/dev/null -o "Dir::Etc::SourceParts=${sources}")
  sudo apt-get "${opts[@]}" update
  sudo DEBIAN_FRONTEND=noninteractive apt-get "${opts[@]}" install --yes --no-install-recommends \
    --allow-downgrades "${APT_PACKAGES[@]}"
  rm -rf "${sources}"
  installed || { echo "error: the pinned versions are not installed" >&2; exit 1; }
fi
for p in "${APT_PACKAGES[@]}"; do
  echo "${p%%=*} $(dpkg-query -W -f='${Version}' "${p%%=*}")"
done
