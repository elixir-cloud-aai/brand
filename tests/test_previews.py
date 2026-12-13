"""Tests of build/previews.py: the previews' table and sizes."""

from __future__ import annotations

import shutil
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "build"))
sys.path.insert(0, str(Path(__file__).parent))

import previews  # noqa: E402
from test_dist import PDFS  # noqa: E402


def test_previews_of_released_pdfs():
    names = [p.name for p in previews.PREVIEWS]
    assert len(set(names)) == len(names)
    assert all(p.pdf in PDFS and p.page >= 1 and p.dpi > 0 for p in previews.PREVIEWS)


@pytest.mark.parametrize(
    ("points", "dpi", "pixels"),
    [
        # The sizes of the previews of release 1.0.0 (Inkscape)
        ((1190.55, 841.89), 150, (2480, 1754)),
        ((436.535, 612.283), 200, (1213, 1701)),
        ((2383.94, 3370.39), 50, (1656, 2341)),
    ],
)
def test_pixel_size(points, dpi, pixels):
    assert previews.pixel_size(*points, dpi) == pixels


def test_png_size(tmp_path):
    path = tmp_path / "a.png"
    path.write_bytes(b"\x89PNG\r\n\x1a\n" + b"\x00\x00\x00\x0dIHDR" + (7).to_bytes(4, "big") + (5).to_bytes(4, "big"))
    assert previews.png_size(path) == (7, 5)
    path.write_bytes(b"GIF89a" + bytes(20))
    with pytest.raises(ValueError, match="not a PNG"):
        previews.png_size(path)


@pytest.mark.skipif(not (shutil.which("pdfinfo") and shutil.which("pdftocairo")), reason="needs Poppler")
def test_render_one(tmp_path):
    preview = previews.PREVIEWS[-1]
    out = previews.render(preview, previews.ROOT / "dist", tmp_path)
    assert previews.png_size(out) == previews.pixel_size(
        *previews.page_size(previews.ROOT / "dist" / preview.pdf, 1), preview.dpi
    )
