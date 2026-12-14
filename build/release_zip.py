"""Package the brand-kit ZIP of a release (Python standard library only).

The ZIP holds the overview PDF, the brand guide (README.md), the licence texts and every logo and
icon file (SVG, PNG, ICO), from a folder that holds only `logos/` and `icons/`
(`build/release_inputs.sh` renders them into `out/brand-kit/`; symbolic links are refused). Every
member is added in path order with a fixed timestamp and mode, so that the ZIP doesn't depend on
file times. The same inputs give the same ZIP, byte for byte, in the same environment: the members
are compressed with Python's zlib, whose output can differ between zlib versions (the release
workflow builds the ZIP once, in `prepare`, and checks the copy that `publish` attaches by its
SHA-256).

Usage: release_zip.py --files <folder> --pdf <brand-kit.pdf> --out <zip>
                      [--readme README.md] [--licenses LICENSES]
"""

from __future__ import annotations

import argparse
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PDF_NAME = "elixir-on-cloud-brand-kit.pdf"
FILES_DIRS = ("logos", "icons")
# The start of the ZIP format's time range: no build date in the ZIP
EPOCH = (1980, 1, 1, 0, 0, 0)
MODE = 0o100644 << 16


class ReleaseZipError(Exception):
    """The inputs can't make a release ZIP."""


def _info(name: str) -> zipfile.ZipInfo:
    info = zipfile.ZipInfo(name, date_time=EPOCH)
    info.compress_type = zipfile.ZIP_DEFLATED
    info.external_attr = MODE
    info.create_system = 3  # Unix, for the mode
    return info


def folder_files(root: Path) -> list[tuple[str, Path]]:
    """Return the logo and icon files of a folder as (member name, path), `logos/` first.

    Raises:
        ReleaseZipError: The folder lacks `logos/` or `icons/`, holds anything else at its top
            level, or holds a symbolic link.
    """
    extra = sorted(p.name for p in root.iterdir() if p.name not in FILES_DIRS)
    if extra:
        raise ReleaseZipError(f"unexpected entries in {root}: {', '.join(extra)} (only logos/ and icons/)")
    files = []
    for d in FILES_DIRS:
        if (root / d).is_symlink() or not (root / d).is_dir():
            raise ReleaseZipError(f"no {d}/ folder in {root}")
        for path in sorted((root / d).rglob("*")):
            if path.is_symlink():
                raise ReleaseZipError(f"symbolic link in the files folder: {path}")
            if path.is_file():
                files.append((path.relative_to(root).as_posix(), path))
    return files


def build(files: Path, pdf: Path, readme: Path, licenses: Path, out: Path) -> Path:
    """Write the release ZIP `out`; raise ReleaseZipError if an input is wrong."""
    texts = sorted(p for p in licenses.glob("*.txt") if p.is_file())
    if not texts:
        raise ReleaseZipError(f"no licence texts in {licenses}")
    out.parent.mkdir(parents=True, exist_ok=True)
    tmp = out.with_name(out.name + ".part")
    try:
        with zipfile.ZipFile(tmp, "w") as dst:
            dst.writestr(_info(PDF_NAME), pdf.read_bytes(), compresslevel=9)
            dst.writestr(_info("README.md"), readme.read_bytes(), compresslevel=9)
            for text in texts:
                dst.writestr(_info(f"LICENSES/{text.name}"), text.read_bytes(), compresslevel=9)
            for name, path in folder_files(files):
                dst.writestr(_info(name), path.read_bytes(), compresslevel=9)
        tmp.replace(out)
    finally:
        # A failed build leaves no partial ZIP
        tmp.unlink(missing_ok=True)
    return out


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--files", type=Path, required=True, help="folder of the logo and icon files")
    parser.add_argument("--pdf", type=Path, required=True, help="overview PDF of the brand kit")
    parser.add_argument("--readme", type=Path, default=ROOT / "README.md", help="brand guide")
    parser.add_argument("--licenses", type=Path, default=ROOT / "LICENSES", help="folder of licence texts")
    parser.add_argument("--out", type=Path, required=True, help="ZIP to write")
    args = parser.parse_args(argv)
    try:
        out = build(args.files, args.pdf, args.readme, args.licenses, args.out)
    except (OSError, ReleaseZipError) as e:
        print(f"error: {e}", file=sys.stderr)
        return 1
    print(f"zip: {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
