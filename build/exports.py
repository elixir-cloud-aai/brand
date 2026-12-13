"""Brand-kit file exports: logos and icons as SVG, plus an Inkscape batch for PNGs.

Writes the SVGs into out/brand-kit/logos/svg/ and out/brand-kit/icons/svg/<colour>/, and an
Inkscape shell script (out/exports.inkscape) that renders every PNG. Run it with
`inkscape --shell < out/exports.inkscape`, then `build/exports-ico.sh` for the ICOs.
"""

from __future__ import annotations

import re
import shutil
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from brandkit import CLEAR, LOGOS, SWATCHES  # noqa: E402
from kit import ICONS, _logo_src  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
KIT = ROOT / "out" / "brand-kit"
LOGO_HEIGHTS = [32, 64, 128, 256, 512, 1024, 2048]
ICON_HEIGHTS = [32, 64, 128, 256, 512, 1024]
LOGO_NAMES = {
    "eoc/logo_elixir_on_cloud_lockup.svg": "lockup-day",
    "eoc/logo_elixir_on_cloud_lockup_night.svg": "lockup-night",
    "eoc/logo_elixir_on_cloud.svg": "wordmark-day",
    "eoc/logo_elixir_on_cloud_night.svg": "wordmark-night",
    "eoc/logo_elixir_on_cloud_mono.svg": "wordmark-mono",
    "eoc/logo_elixir_on_cloud_mark.svg": "logomark-day",
    "eoc/logo_elixir_on_cloud_mark_night.svg": "logomark-night",
}


def logo_svg(rel: str, kind: str, padded: bool, square: bool = False) -> str:
    """Standalone SVG of a logo, trimmed to its drawing or with clear space x."""
    body, w, h, vb = _logo_src(rel)
    x0, y0, w, h = (float(v) for v in vb.split())
    c = CLEAR[kind] * h if padded else 0.0
    x0, y0, w, h = x0 - c, y0 - c, w + 2 * c, h + 2 * c
    if square and w != h:
        d = abs(w - h) / 2
        if w > h:
            y0, h = y0 - d, w
        else:
            x0, w = x0 - d, h
    # keep the source's own xmlns declarations if the body needs them
    return (f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" '
            f'xmlns:inkscape="http://www.inkscape.org/namespaces/inkscape" '
            f'xmlns:sodipodi="http://sodipodi.sourceforge.net/DTD/sodipodi-0.dtd" '
            f'xmlns:rdf="http://www.w3.org/1999/02/22-rdf-syntax-ns#" xmlns:cc="http://creativecommons.org/ns#" '
            f'xmlns:dc="http://purl.org/dc/elements/1.1/" xmlns:serif="http://www.serif.com/" '
            f'viewBox="{x0:.3f} {y0:.3f} {w:.3f} {h:.3f}" width="{w:.3f}" height="{h:.3f}">'
            f"{body}</svg>\n")


def main() -> None:
    for d in ("logos", "icons"):
        if (KIT / d).exists():
            shutil.rmtree(KIT / d)
    cmds: list[str] = []

    kinds = {rel: kind for rel, kind, _, _ in LOGOS}
    for rel, name in LOGO_NAMES.items():
        for padded in (False, True):
            tag = f"{name}-{'clearspace' if padded else 'trimmed'}"
            svg = KIT / "logos/svg" / f"{tag}.svg"
            svg.parent.mkdir(parents=True, exist_ok=True)
            svg.write_text(logo_svg(rel, kinds[rel], padded), encoding="utf-8")
            for hpx in LOGO_HEIGHTS:
                png = KIT / f"logos/png/{hpx}" / f"{tag}.png"
                png.parent.mkdir(parents=True, exist_ok=True)
                cmds.append(f"file-open:{svg}; export-filename:{png}; export-height:{hpx}; "
                            f"export-background-opacity:0; export-do; file-close")
            if name.startswith("logomark"):
                sq = KIT / "logos/ico-src" / f"{tag}.svg"
                sq.parent.mkdir(parents=True, exist_ok=True)
                sq.write_text(logo_svg(rel, kinds[rel], padded, square=True), encoding="utf-8")
                pngsq = KIT / "logos/ico-src" / f"{tag}-256.png"
                cmds.append(f"file-open:{sq}; export-filename:{pngsq}; export-height:256; "
                            f"export-background-opacity:0; export-do; file-close")

    colours = [(re.sub(r"\s+", "-", n.lower()), c) for c, n, _, _ in SWATCHES]
    for name, body in ICONS.items():
        for cname, col in colours:
            svg = KIT / f"icons/svg/{cname}" / f"{name}.svg"
            svg.parent.mkdir(parents=True, exist_ok=True)
            svg.write_text(
                f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" width="24" height="24" '
                f'fill="none" stroke="{col}" stroke-width="1.8" stroke-linecap="round" '
                f'stroke-linejoin="round">{body}</svg>\n', encoding="utf-8")
            for hpx in ICON_HEIGHTS:
                png = KIT / f"icons/png/{cname}/{hpx}" / f"{name}.png"
                png.parent.mkdir(parents=True, exist_ok=True)
                cmds.append(f"file-open:{svg}; export-filename:{png}; export-height:{hpx}; "
                            f"export-background-opacity:0; export-do; file-close")

    (ROOT / "out/exports.inkscape").write_text("\n".join(cmds) + "\nquit\n", encoding="utf-8")
    print(len(cmds), "exports")


if __name__ == "__main__":
    main()
