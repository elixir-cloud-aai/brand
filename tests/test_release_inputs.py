"""Tests of a build of the release inputs (build/release_inputs.sh): the brand-kit ZIP and previews.

They check the folder that the environment variable EOC_RELEASE_INPUTS names (the CI and release
workflows set it after the build) and are skipped without it.
"""

from __future__ import annotations

import hashlib
import os
import sys
import zipfile
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "build"))

import previews  # noqa: E402

ZIP_NAME = "elixir-on-cloud-brand-kit.zip"


@pytest.fixture(scope="module")
def built() -> Path:
    folder = os.environ.get("EOC_RELEASE_INPUTS")
    if not folder:
        pytest.skip("no build of the release inputs (set EOC_RELEASE_INPUTS)")
    path = Path(folder)
    assert path.is_dir(), f"EOC_RELEASE_INPUTS: no folder {path}"
    return path


@pytest.fixture(scope="module")
def members(built) -> dict[str, bytes]:
    with zipfile.ZipFile(built / ZIP_NAME) as z:
        assert z.testzip() is None
        return {i.filename: z.read(i) for i in z.infolist()}


def test_zip_head(members):
    names = list(members)
    licences = sorted(f"LICENSES/{p.name}" for p in (ROOT / "LICENSES").glob("*.txt"))
    assert names[: 2 + len(licences)] == ["elixir-on-cloud-brand-kit.pdf", "README.md", *licences]
    assert members["elixir-on-cloud-brand-kit.pdf"] == (ROOT / "dist" / "elixir-on-cloud-brand-kit.pdf").read_bytes()
    assert members["README.md"] == (ROOT / "README.md").read_bytes()


def test_zip_has_every_icon(members):
    """Every icon master, in every colour, as SVG, byte for byte."""
    masters = {p.relative_to(ROOT / "icons").as_posix(): p for p in (ROOT / "icons").glob("*/*.svg")}
    svgs = {n.removeprefix("icons/svg/") for n in members if n.startswith("icons/svg/") and n.endswith(".svg")}
    assert masters
    assert svgs == set(masters)
    assert sorted(n for n, p in masters.items() if members[f"icons/svg/{n}"] != p.read_bytes()) == []


def test_zip_has_logos(members):
    for part in ("logos/svg/", "logos/png/", "logos/ico/", "icons/png/"):
        assert any(n.startswith(part) for n in members), part
    pngs = [n for n in members if n.endswith(".png")]
    assert all(members[n].startswith(b"\x89PNG\r\n\x1a\n") for n in pngs)
    icos = [n for n in members if n.endswith(".ico")]
    assert icos and all(members[n].startswith(b"\x00\x00\x01\x00") for n in icos)


def test_previews(built):
    names = sorted(p.name for p in (built / "previews").iterdir())
    assert names == sorted(p.name for p in previews.PREVIEWS)
    for p in previews.PREVIEWS:
        size = previews.pixel_size(*previews.page_size(ROOT / "dist" / p.pdf, p.page), p.dpi)
        assert previews.png_size(built / "previews" / p.name) == size, p.name


def test_checksums(built):
    lines = (built / "SHA256SUMS").read_text(encoding="utf-8").splitlines()
    sums = dict(reversed(line.split("  ", 1)) for line in lines)
    assert sorted(sums) == sorted([ZIP_NAME, *(f"previews/{p.name}" for p in previews.PREVIEWS)])
    for name, digest in sums.items():
        assert hashlib.sha256((built / name).read_bytes()).hexdigest() == digest, name
