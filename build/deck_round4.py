"""Round 4 request batch for the live Google Slides template (14 Dec 2026).

1. Trust slide (p7): move each step's two text lines so their rendered ink block is centred on
   the icon (and so on the band's centre line, which the icons share). `dy` is measured on
   Google's PDF export (icon ink centre minus text ink centre).
2. Where we sit (p3): new `where-ecp` graphic (Priority Area icon one icon width after the Tier
   label, deck.where_prog_x()) and its label moved with it.

Usage: deck_round4.py <where-ecp contentUrl> <dy pt>   (prints the JSON request list)
"""

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import deck  # noqa: E402

EMU = 12700
TRUST_TEXT = ["p7_i7", "p7_i8", "p7_i10", "p7_i11", "p7_i13", "p7_i14"]
OLD_GRAPHIC, NEW_GRAPHIC = "r3_s3_graphic", "r4_s3_graphic"
OLD_PROG_X = 420.0  # round-3 x of the Priority Area icon (pt)


def main(url: str, dy: float) -> list[dict]:
    g = deck.L["where"]
    from PIL import Image

    with Image.open(Path(__file__).resolve().parents[1] / "out" / "deck-assets" / "where-ecp.png") as im:
        pw, ph = (v * 72 / 300 for v in im.size)  # the PNG's own size in pt (300 dpi)
    r: list[dict] = [
        {
            "updatePageElementTransform": {
                "objectId": oid,
                "applyMode": "RELATIVE",
                "transform": {"scaleX": 1, "scaleY": 1, "translateX": 0, "translateY": round(dy * EMU), "unit": "EMU"},
            }
        }
        for oid in TRUST_TEXT
    ]
    r.append({"deleteObject": {"objectId": OLD_GRAPHIC}})
    r.append(
        {
            "createImage": {
                "objectId": NEW_GRAPHIC,
                "url": url,
                "elementProperties": {
                    "pageObjectId": "p3",
                    "size": {
                        "width": {"magnitude": round(pw * EMU), "unit": "EMU"},
                        "height": {"magnitude": round(ph * EMU), "unit": "EMU"},
                    },
                    "transform": {
                        "scaleX": 1,
                        "scaleY": 1,
                        "translateX": round(g["x"] * EMU),
                        "translateY": round(g["y"] * EMU),
                        "unit": "EMU",
                    },
                },
            }
        }
    )
    # move the Priority Area label by the icon's shift; RELATIVE keeps the box's own size and scale
    dx = deck.where_prog_x()[1] - OLD_PROG_X
    r.append(
        {
            "updatePageElementTransform": {
                "objectId": "r3_s3_prog1",
                "applyMode": "RELATIVE",
                "transform": {"scaleX": 1, "scaleY": 1, "translateX": round(dx * EMU), "translateY": 0, "unit": "EMU"},
            }
        }
    )
    return r


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    print(json.dumps(main(sys.argv[1], float(sys.argv[2]))))
