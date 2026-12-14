"""Tests of dist/: the final PDFs that a release attaches as they are."""

from __future__ import annotations

import pytest

from helpers import DIST, PDFS


@pytest.mark.parametrize("name", PDFS)
def test_pdf(name):
    assert (DIST / name).read_bytes().startswith(b"%PDF-")


def test_only_pdfs_committed():
    """Nothing generated besides the PDFs: the workflow builds the ZIP and the previews."""
    files = sorted(p.relative_to(DIST).as_posix() for p in DIST.rglob("*") if p.is_file())
    assert files == sorted(PDFS)
