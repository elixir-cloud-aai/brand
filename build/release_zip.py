"""Package the brand-kit ZIP of a release from committed files (Python standard library only).

The ZIP holds the overview PDF, the brand guide (README.md), the licence texts and every logo and
icon file (SVG, PNG, ICO). The logo and icon files come from a files archive that holds only
`logos/` and `icons/` (`build/exports.sh` writes it as `out/brand-kit-files.zip`; a release
commits it as `dist/brand-kit-files.zip`), copied member by member with the same bytes; the other
members are added with a fixed timestamp and mode. The same inputs give the same ZIP, byte for
byte, in the same environment: the members are compressed again with Python's zlib, whose output
can differ between zlib versions (the release workflow builds the ZIP once, in `prepare`, and
checks the copy that `publish` attaches by its SHA-256). Nothing is rendered here: the release
workflow runs this script on the files of the tagged commit, without Inkscape and without
third-party logos.

Usage: release_zip.py --files <files.zip> --pdf <brand-kit.pdf> --out <zip>
                      [--readme README.md] [--licenses LICENSES]
"""

from __future__ import annotations

import argparse
import sys
import zipfile
from pathlib import Path, PurePosixPath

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


def _check_member(name: str) -> None:
    path = PurePosixPath(name)
    if "\\" in name or path.is_absolute() or ".." in path.parts or not path.parts or path.parts[0] not in FILES_DIRS:
        raise ReleaseZipError(f"unexpected member in the files archive: {name!r} (only logos/ and icons/)")


def build(files: Path, pdf: Path, readme: Path, licenses: Path, out: Path) -> Path:
    """Write the release ZIP `out`; raise ReleaseZipError if an input is wrong."""
    texts = sorted(p for p in licenses.glob("*.txt") if p.is_file())
    if not texts:
        raise ReleaseZipError(f"no licence texts in {licenses}")
    with zipfile.ZipFile(files) as src:
        infos = src.infolist()
        names = [i.filename for i in infos]
        for name in names:
            _check_member(name)
        if len(set(names)) != len(names):
            dups = sorted({n for n in names if names.count(n) > 1})
            raise ReleaseZipError(f"duplicate member in the files archive: {', '.join(dups)}")
        out.parent.mkdir(parents=True, exist_ok=True)
        tmp = out.with_name(out.name + ".part")
        try:
            with zipfile.ZipFile(tmp, "w") as dst:
                dst.writestr(_info(PDF_NAME), pdf.read_bytes(), compresslevel=9)
                dst.writestr(_info("README.md"), readme.read_bytes(), compresslevel=9)
                for text in texts:
                    dst.writestr(_info(f"LICENSES/{text.name}"), text.read_bytes(), compresslevel=9)
                for info in infos:
                    dst.writestr(info, src.read(info), compress_type=info.compress_type)
            tmp.replace(out)
        finally:
            # A failed build leaves no partial ZIP
            tmp.unlink(missing_ok=True)
    return out


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--files", type=Path, required=True, help="archive of the logo and icon files")
    parser.add_argument("--pdf", type=Path, required=True, help="overview PDF of the brand kit")
    parser.add_argument("--readme", type=Path, default=ROOT / "README.md", help="brand guide")
    parser.add_argument("--licenses", type=Path, default=ROOT / "LICENSES", help="folder of licence texts")
    parser.add_argument("--out", type=Path, required=True, help="ZIP to write")
    args = parser.parse_args(argv)
    try:
        out = build(args.files, args.pdf, args.readme, args.licenses, args.out)
    except (OSError, zipfile.BadZipFile, ReleaseZipError) as e:
        print(f"error: {e}", file=sys.stderr)
        return 1
    print(f"zip: {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
