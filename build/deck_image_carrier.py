"""Image carrier for editing the live Google Slides deck in place.

The Slides API inserts images only from URLs Google can fetch. This writes a small .pptx with one
slide per PNG from out/deck-assets/ (picture named after the PNG, its name also as text). Upload it
to Drive converted to Google Slides; a Slides read of that copy gives each picture a short-lived
`contentUrl` (about 30 minutes) that `createImage` on the live deck accepts. No sharing change.

Usage: deck_image_carrier.py <out.pptx> <png name> [<png name> ...]
"""
import sys
from pathlib import Path

from PIL import Image
from pptx import Presentation
from pptx.util import Emu

ASSETS = Path(__file__).resolve().parents[1] / "out" / "deck-assets"
EMU_PT = 12700


def main(out: str, names: list[str]) -> None:
    prs = Presentation()
    prs.slide_width, prs.slide_height = Emu(12192000), Emu(6858000)
    for n in names:
        s = prs.slides.add_slide(prs.slide_layouts[6])
        f = ASSETS / f"{n}.png"
        with Image.open(f) as im:
            w, h = im.size
        pic = s.shapes.add_picture(str(f), 0, 0, Emu(round(w * 72 / 300 * EMU_PT)),
                                   Emu(round(h * 72 / 300 * EMU_PT)))
        pic.name = n
        tb = s.shapes.add_textbox(0, Emu(6000000), Emu(3000000), Emu(400000))
        tb.text_frame.text = n
    prs.save(out)
    print(out)


if __name__ == "__main__":
    if len(sys.argv) < 3:
        sys.exit(__doc__)
    main(sys.argv[1], sys.argv[2:])
