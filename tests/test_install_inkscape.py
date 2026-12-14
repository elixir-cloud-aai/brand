"""Tests of build/install_inkscape.sh with a stub AppImage and a stub curl (no download)."""

from __future__ import annotations

import hashlib
import os
import shutil
import subprocess
import textwrap

import pytest

from helpers import ROOT

pytestmark = pytest.mark.skipif(
    not all(shutil.which(t) for t in ("bash", "sha256sum")), reason="needs bash and sha256sum"
)

VERSION = "9.9.9"
# The stub AppImage: --appimage-extract writes squashfs-root/AppRun, which prints a version line
APPIMAGE = textwrap.dedent(
    f"""\
    #!/usr/bin/env bash
    if [[ "$1" == "--appimage-extract" ]]; then
      mkdir -p squashfs-root
      printf '#!/usr/bin/env bash\\necho "Inkscape {VERSION} (stub)"\\n' > squashfs-root/AppRun
      chmod +x squashfs-root/AppRun
      echo "squashfs-root/AppRun"
    fi
    """
)


@pytest.fixture
def setup(tmp_path):
    """A copy of the script with a pin file for the stub, and a PATH whose curl copies the stub."""
    repo = tmp_path / "repo"
    (repo / "build").mkdir(parents=True)
    shutil.copy2(ROOT / "build" / "install_inkscape.sh", repo / "build")
    stub = tmp_path / "stub.AppImage"
    stub.write_text(APPIMAGE)
    digest = hashlib.sha256(stub.read_bytes()).hexdigest()
    (repo / "build" / "release-tools.env").write_text(
        f"INKSCAPE_VERSION={VERSION}\nINKSCAPE_APPIMAGE_URL=https://example.invalid/stub\n"
        f"INKSCAPE_APPIMAGE_SHA256={digest}\n"
    )
    bin_dir = tmp_path / "bin"
    bin_dir.mkdir()
    curl = bin_dir / "curl"
    # Copies the stub to the file named after --output; counts its calls
    curl.write_text(
        "#!/usr/bin/env bash\n"
        f'echo call >> "{tmp_path}/curl-calls"\n'
        'while [[ $# -gt 0 ]]; do [[ "$1" == "--output" ]] && out="$2"; shift; done\n'
        f'cp "{stub}" "$out"\n'
    )
    curl.chmod(0o755)
    env = {**os.environ, "PATH": f"{bin_dir}{os.pathsep}{os.environ['PATH']}"}
    return repo, tmp_path, env


def run(repo, env, folder):
    return subprocess.run(
        ["bash", str(repo / "build" / "install_inkscape.sh"), str(folder)],
        capture_output=True,
        text=True,
        env=env,
    )


def test_stdout_is_only_the_path(setup):
    repo, tmp_path, env = setup
    folder = tmp_path / "inkscape"
    expected = f"{folder}/squashfs-root/AppRun\n"
    first = run(repo, env, folder)
    assert first.returncode == 0, first.stderr
    assert first.stdout == expected
    again = run(repo, env, folder)
    assert again.returncode == 0, again.stderr
    assert again.stdout == expected
    # The checked download is reused
    assert (tmp_path / "curl-calls").read_text().count("call") == 1


def test_bad_download_fails_without_stdout(setup):
    repo, tmp_path, env = setup
    pins = repo / "build" / "release-tools.env"
    pins.write_text(pins.read_text().replace("SHA256=", "SHA256=0", 1)[:-2] + "\n")
    result = run(repo, env, tmp_path / "inkscape")
    assert result.returncode != 0
    assert result.stdout == ""
