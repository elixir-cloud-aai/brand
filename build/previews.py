"""PNG previews of the final PDFs in dist/ (Poppler's pdfinfo and pdftocairo).

Each preview is one page of a PDF, rendered by pdftocairo (cairo, as Inkscape renders) at the
resolution of the original previews; the pixel size is the page size at that resolution, rounded
to the nearest pixel as Inkscape rounds it. pdftocairo renders at the resolution and crops to that
size (it rounds sizes up, by less than a pixel); a preview of another size is an error.

Usage: previews.py <out-dir> [--dist dist]
"""

from __future__ import annotations

import argparse
import re
import subprocess
import sys
from pathlib import Path
from typing import NamedTuple

ROOT = Path(__file__).resolve().parents[1]


class Preview(NamedTuple):
    """One preview: its file name, the PDF in dist/, the page (from 1) and the resolution."""

    name: str
    pdf: str
    page: int
    dpi: int


PREVIEWS = [
    Preview("brand-kit-p1.png", "elixir-on-cloud-brand-kit.pdf", 1, 150),
    Preview("brand-kit-p2.png", "elixir-on-cloud-brand-kit.pdf", 2, 150),
    Preview("flyer-front.png", "elixir-on-cloud-flyer-a5.pdf", 1, 200),
    Preview("flyer-back.png", "elixir-on-cloud-flyer-a5.pdf", 2, 200),
    Preview("poster-a0.png", "elixir-on-cloud-poster-a0.pdf", 1, 50),
]
"""The previews a release attaches; keep in sync with `.github/workflows/release.yml`."""

_PAGE_SIZE = re.compile(r"^Page\s+\d+\s+size:\s+([\d.]+) x ([\d.]+) pts", re.M)


def pixel_size(width_pt: float, height_pt: float, dpi: int) -> tuple[int, int]:
    """Return the pixel size of a page of `width_pt` x `height_pt` points at `dpi`."""
    return round(width_pt * dpi / 72), round(height_pt * dpi / 72)


def page_size(pdf: Path, page: int) -> tuple[float, float]:
    """Return the size of a page of `pdf` in points (pdfinfo)."""
    info = subprocess.run(
        ["pdfinfo", "-f", str(page), "-l", str(page), str(pdf)], capture_output=True, text=True, check=True
    ).stdout
    m = _PAGE_SIZE.search(info)
    if not m:
        raise ValueError(f"no size of page {page} in pdfinfo's output for {pdf}")
    return float(m.group(1)), float(m.group(2))


def render(preview: Preview, dist: Path, out: Path) -> Path:
    """Render one preview into `out`; return its path."""
    pdf = dist / preview.pdf
    width, height = pixel_size(*page_size(pdf, preview.page), preview.dpi)
    target = out / preview.name
    page = str(preview.page)
    subprocess.run(
        ["pdftocairo", "-png", "-singlefile", "-f", page, "-l", page,
         "-r", str(preview.dpi), "-W", str(width), "-H", str(height), str(pdf), str(target.with_suffix(""))],
        check=True,
    )  # fmt: skip
    if not target.is_file():
        raise FileNotFoundError(f"pdftocairo wrote no {target}")
    if png_size(target) != (width, height):
        raise ValueError(f"{target}: {png_size(target)} pixels, expected {(width, height)}")
    return target


def png_size(path: Path) -> tuple[int, int]:
    """Return the pixel size of a PNG file (from its header)."""
    head = path.read_bytes()[:24]
    if head[:8] != b"\x89PNG\r\n\x1a\n" or head[12:16] != b"IHDR":
        raise ValueError(f"{path}: not a PNG file")
    return int.from_bytes(head[16:20], "big"), int.from_bytes(head[20:24], "big")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("out", type=Path, help="folder to write the previews into")
    parser.add_argument("--dist", type=Path, default=ROOT / "dist", help="folder of the final PDFs")
    args = parser.parse_args(argv)
    args.out.mkdir(parents=True, exist_ok=True)
    for preview in PREVIEWS:
        print(f"preview: {render(preview, args.dist, args.out)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
