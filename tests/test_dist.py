"""Tests of dist/: the final PDFs that a release attaches as they are."""

from __future__ import annotations

import pytest

from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DIST = ROOT / "dist"

# The PDFs a release attaches from dist/; the release workflow builds the other assets (the
# brand-kit ZIP and the previews, build/release_inputs.sh). Keep in sync with
# `.github/workflows/release.yml`
PDFS = [
    "elixir-on-cloud-brand-kit.pdf",
    "elixir-on-cloud-flyer-a5.pdf",
    "elixir-on-cloud-poster-a0.pdf",
    "elixir-on-cloud-deck.pdf",
]


@pytest.mark.parametrize("name", PDFS)
def test_pdf(name):
    assert (DIST / name).read_bytes().startswith(b"%PDF-")


def test_only_pdfs_committed():
    """Nothing generated besides the PDFs: the workflow builds the ZIP and the previews."""
    files = sorted(p.relative_to(DIST).as_posix() for p in DIST.rglob("*") if p.is_file())
    assert files == sorted(PDFS)
