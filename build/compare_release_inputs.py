"""Compare two builds of the release inputs: brand-kit ZIPs and folders of PNG previews.

For example, the inputs that the release workflow built in a fork's dry run against those built
locally (build/release_inputs.sh), or a new build against the files of an earlier release.

Each member of the ZIPs (folders are skipped) and each preview is compared:

- missing or extra members and previews are differences;
- SVG and every other non-image member (PDF, README.md, licences): bytes must be equal;
- ICO: byte equality is reported; if the bytes differ, every image in the file is compared as a
  PNG is (ImageMagick versions write different bytes for the same pixels);
- PNG: byte equality is reported; if the bytes differ, the pixels are compared (RGBA): the sizes
  must be equal, and the pixels within the thresholds below.

Pixel thresholds (per image; channel values 0-255):

- ``--max-mean`` (default 0.5): the mean difference over all channels of all pixels;
- ``--tolerance`` (default 32) and ``--max-share`` (default 0.001): at most that share of the
  pixels may differ by more than the tolerance in any channel (anti-aliasing of edges and text
  between renderer versions stays within them; a changed design does not).

Exit status: 0 if everything is within the thresholds, 1 otherwise, 2 for wrong arguments or
unreadable inputs. The report lists every file that isn't byte-equal and a summary.

Usage: compare_release_inputs.py --zip <a.zip> <b.zip> --previews <dir-a> <dir-b>
                                 [--max-mean M] [--tolerance T] [--max-share S]
"""

from __future__ import annotations

import argparse
import io
import sys
import zipfile
from dataclasses import dataclass, field
from pathlib import Path

from PIL import Image, ImageChops

IMAGE_TYPES = (".png", ".ico")


@dataclass(frozen=True)
class Thresholds:
    """Pixel thresholds of one image comparison."""

    max_mean: float = 0.5
    tolerance: int = 32
    max_share: float = 0.001


@dataclass
class PixelDiff:
    """Pixel differences of two images of the same size."""

    size: tuple[int, int]
    max_diff: int
    mean_diff: float
    differing: int
    over_tolerance: int

    def within(self, t: Thresholds) -> bool:
        pixels = self.size[0] * self.size[1]
        return self.mean_diff <= t.max_mean and self.over_tolerance <= t.max_share * pixels

    def __str__(self) -> str:
        pixels = self.size[0] * self.size[1]
        return (
            f"{self.size[0]}x{self.size[1]}, max {self.max_diff}, mean {self.mean_diff:.3f}, "
            f"differing {self.differing}/{pixels}, over tolerance {self.over_tolerance}"
        )


@dataclass
class Result:
    """Outcome of one file: name, status (equal, within, differs, missing, extra) and details."""

    name: str
    status: str
    details: list[str] = field(default_factory=list)

    @property
    def ok(self) -> bool:
        return self.status in ("equal", "within")


def pixel_diff(a: Image.Image, b: Image.Image, tolerance: int) -> PixelDiff | None:
    """Return the pixel differences of two images, or None if their sizes differ."""
    if a.size != b.size:
        return None
    diff = ImageChops.difference(a.convert("RGBA"), b.convert("RGBA"))
    bands = diff.split()
    total = sum(sum(value * count for value, count in enumerate(band.histogram())) for band in bands)
    pixels = a.size[0] * a.size[1]
    largest = bands[0]
    for band in bands[1:]:
        largest = ImageChops.lighter(largest, band)
    hist = largest.histogram()
    return PixelDiff(
        size=a.size,
        max_diff=largest.getextrema()[1],
        mean_diff=total / (pixels * len(bands)) if pixels else 0.0,
        differing=pixels - hist[0],
        over_tolerance=sum(hist[tolerance + 1 :]),
    )


def _ico_images(data: bytes) -> dict[tuple[int, int], Image.Image]:
    with Image.open(io.BytesIO(data)) as ico:
        images = {}
        for size in sorted(ico.ico.sizes()):
            ico.size = size
            images[size] = ico.copy()
        return images


def compare_bytes(name: str, a: bytes, b: bytes, t: Thresholds) -> Result:
    """Compare one file given by its bytes in both builds."""
    if a == b:
        return Result(name, "equal")
    suffix = Path(name).suffix.lower()
    try:
        if suffix == ".png":
            pairs = {"": (Image.open(io.BytesIO(a)), Image.open(io.BytesIO(b)))}
        elif suffix == ".ico":
            ia, ib = _ico_images(a), _ico_images(b)
            if set(ia) != set(ib):
                return Result(name, "differs", [f"bytes differ; image sizes {sorted(ia)} vs {sorted(ib)}"])
            pairs = {f"{w}x{h}: ": (ia[(w, h)], ib[(w, h)]) for w, h in ia}
        else:
            return Result(name, "differs", [f"bytes differ ({len(a)} vs {len(b)} bytes)"])
    except OSError as e:
        return Result(name, "differs", [f"bytes differ; not readable as an image: {e}"])
    details, ok = ["bytes differ"], True
    for label, (ia, ib) in pairs.items():
        d = pixel_diff(ia, ib, t.tolerance)
        if d is None:
            details.append(f"{label}size {ia.size[0]}x{ia.size[1]} vs {ib.size[0]}x{ib.size[1]}")
            ok = False
        else:
            details.append(f"{label}{d}")
            ok = ok and d.within(t)
    return Result(name, "within" if ok else "differs", details)


def compare_sets(a: dict[str, bytes], b: dict[str, bytes], t: Thresholds) -> list[Result]:
    """Compare two sets of files (name -> bytes)."""
    results = [Result(n, "missing", ["only in the first"]) for n in sorted(set(a) - set(b))]
    results += [Result(n, "extra", ["only in the second"]) for n in sorted(set(b) - set(a))]
    results += [compare_bytes(n, a[n], b[n], t) for n in sorted(set(a) & set(b))]
    return results


def zip_members(path: Path) -> dict[str, bytes]:
    """Return the files of a ZIP (folders skipped) as name -> bytes."""
    with zipfile.ZipFile(path) as z:
        names = [i.filename for i in z.infolist() if not i.is_dir()]
        if len(set(names)) != len(names):
            raise ValueError(f"{path}: duplicate members")
        return {n: z.read(n) for n in names}


def folder_files(path: Path) -> dict[str, bytes]:
    """Return the files of a folder (not recursive) as name -> bytes."""
    if not path.is_dir():
        raise NotADirectoryError(f"{path}: not a folder")
    return {p.name: p.read_bytes() for p in sorted(path.iterdir()) if p.is_file()}


def report(title: str, results: list[Result]) -> list[str]:
    """Return the report lines of one comparison."""
    counts: dict[str, int] = {}
    for r in results:
        key = r.status
        if r.status in ("equal", "within", "differs"):
            key = f"{Path(r.name).suffix.lower() or '(none)'} {r.status}"
        counts[key] = counts.get(key, 0) + 1
    lines = [f"== {title}: {len(results)} files"]
    lines += [f"   {k:<20} {v}" for k, v in sorted(counts.items())]
    for r in results:
        if r.status != "equal":
            lines.append(f"   {r.status.upper():<8} {r.name}: {'; '.join(r.details)}")
    return lines


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--zip", nargs=2, type=Path, metavar=("A", "B"), required=True, help="two brand-kit ZIPs")
    parser.add_argument("--previews", nargs=2, type=Path, metavar=("A", "B"), required=True, help="two preview folders")
    parser.add_argument("--max-mean", type=float, default=Thresholds.max_mean, help="mean channel difference")
    parser.add_argument("--tolerance", type=int, default=Thresholds.tolerance, help="channel difference per pixel")
    parser.add_argument("--max-share", type=float, default=Thresholds.max_share, help="share of pixels over tolerance")
    args = parser.parse_args(argv)
    if not 0 <= args.tolerance <= 255:
        parser.error("--tolerance must be 0-255")
    t = Thresholds(args.max_mean, args.tolerance, args.max_share)
    try:
        zips = compare_sets(zip_members(args.zip[0]), zip_members(args.zip[1]), t)
        previews = compare_sets(folder_files(args.previews[0]), folder_files(args.previews[1]), t)
    except (OSError, ValueError, zipfile.BadZipFile) as e:
        print(f"error: {e}", file=sys.stderr)
        return 2
    lines = report(f"brand-kit ZIP {args.zip[0]} vs {args.zip[1]}", zips)
    lines += report(f"previews {args.previews[0]} vs {args.previews[1]}", previews)
    failed = [r for r in zips + previews if not r.ok]
    lines.append(
        f"== result: {'within the thresholds' if not failed else f'{len(failed)} over the thresholds'} "
        f"(max mean {t.max_mean}, tolerance {t.tolerance}, max share {t.max_share})"
    )
    print("\n".join(lines))
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
