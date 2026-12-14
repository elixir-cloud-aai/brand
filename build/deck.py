"""ELIXIR On-Cloud slide deck (ECP WP4 D4.7) as a .pptx on the ELIXIR template 2025.

Spec: the deck playbook (slide table, speaker notes); words: ../wording.md (via the constants of
flyer.py and poster.py, which quote it, plus the deck-only lines below). Graphics: out/deck-assets/
(build/deck_assets.py draws them from the same layout table, so labels and graphics line up).

Every word is native text; every graphic a PNG placed at its pixel size (300 dpi, so the placed
aspect equals the pixel aspect). Units: points on a 960 x 540 pt slide.

    .venv/bin/python build/deck_assets.py    # SVG masters + PNGs (Inkscape, outside the sandbox)
    .venv/bin/python build/deck.py           # out/elixir-on-cloud-deck.pptx
"""

from __future__ import annotations

import copy
import io
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import kit  # noqa: E402
from kit import GREY, LINE, MUTED as _POSTER_MUTED, ON_DARK_MUTED, ORANGE, PAPER, PT, ROYAL, TEAL, TINT  # noqa: E402
from flyer import (AUXILIARY, CHAIN, COMMITMENTS, CONTACT, CORE, FUNDING, HOPS, ON_DARK,  # noqa: E402
                   PERSONAS, PILLARS, PLUG_IN, TESTBED_LINE, TRUST_STEPS, URLS, VISION)
from poster import AS_OF, FIGURES, LEVEL_LEGEND, SITES, WHEEL_GROUPS  # noqa: E402
from geo import Map  # noqa: E402

import logopaths  # noqa: E402

REPO = Path(__file__).resolve().parents[1]
# ELIXIR's slide template and standard slides are third-party files outside this repository:
# build/logos.toml ([template]) and the settings EOC_DECK_TEMPLATE, EOC_ELIXIR_STD_SLIDES
TEMPLATE = logopaths.resolve("template", "elixir-template-2025", must_exist=False)
ELIXIR_STD = logopaths.resolve("template", "elixir-standard-slides-2026-11", must_exist=False)
ELIXIR_STD_SLIDE = 31
ASSETS = REPO / "out" / "deck-assets"
OUT = REPO / "out" / "elixir-on-cloud-deck.pptx"

# =================================================================================================
# Layout table: every position and size of the deck, in pt (slide 960 x 540). deck_assets.py reads
# the graphic sizes and inner geometry from here.
# =================================================================================================
SW, SH = 960.0, 540.0
X0, X1 = 56.0, 904.0                 # body area left and right (template body placeholder)
SUB_TOP = 101.0                      # subtitle box top, 20 pt grey, under the template title
CARD = (56.0, 146.0, 848.0, 294.0)   # dark royal card (Toolkit, Trust, Testbed); bottom at 440
CARD_P = 28.0                        # padding inside the card
CARD_R = 16.0                        # corner radius of the card
LOGO_CORNER = (840.0, 440.0)         # template ELIXIR logo: nothing at x > 840 and y > 440
BODY_Y = (107.0, 450.0)              # body area top and bottom (template body placeholder)
DESC = 0.24                          # Open Sans descender depth (ink) in em, as poster.py
DARK_TEAL = "#167F92"                # teal for text on light slides (~4.5:1 on #FAFAFA); graphics keep TEAL
BUBBLE = LINE                        # persona bubbles: kit LINE #D5DDE2, 1.32:1 on #FAFAFA, royal text 9.5:1
DPI = 300

SIZE = dict(title=32, sub=20, label=14, small=12)
LH = 1.362          # Open Sans line height (hhea ascender + descender) in em
ASC = 1.069         # Open Sans ascender in em (baseline below the box top at 100 % spacing)
CAP = 0.714         # Open Sans cap height in em
LH_HAND, ASC_HAND = 1.354, 1.042  # Patrick Hand

L = {
    # slide 1: title
    # round 3 (review v5): lockup moved up and smaller, the title "ELIXIR On-Cloud" below it
    "title_lockup": dict(right=921.0, top=56.0, w=340.0),
    "title_text": dict(right=921.0, top=176.0, size=48),
    "title_positioning": dict(right=921.0, gap=16.0, size=18),
    # slide 2: why analyses travel (one graphic, no words)
    "why": dict(x=56.0, y=152.0, w=848.0, h=286.0, hub=(424.0, 44.0), hub_r=34.0, site_y=212.0,
                site=88.0, site_dx=196.0, badge_r=18.0, arrow_gap=8.0),
    # round 3: problem (data moved to the analysis: blocked) and solution (analysis moved to the
    # data), side by side; one graphic at (x, y), native labels under each half
    "why2": dict(x=56.0, y=146.0, w=848.0, h=232.0, hub_y=34.0, hub_r=30.0, site_y=172.0,
                 site=60.0, site_dx=92.0, badge_r=13.0, arrow_gap=6.0, stop_r=10.0,
                 head=18, head_top=386.0, cap=14, cap_gap=4.0),
    # round 3, slide 3: ECP icon -> four work-package themes -> ELIXIR On-Cloud; Tier and Priority
    # Area below. Slide coordinates; the graphic spans (x, y, w, h)
    "where": dict(x=56.0, y=118.0, w=783.0, h=322.0,
                  ecp_h=96.0, ecp_cx=136.0, ecp_label=16, ecp_label_w=170.0,
                  rows=(150.0, 206.0, 262.0, 318.0), wp_icon=32.0, wp_x=286.0, wp_text_gap=14.0,
                  wp_num=16, wp_theme=20, brace_l=258.0, brace_r=452.0, brace_top=132.0,
                  brace_bot=336.0, arrow=(470.0, 524.0), lockup_x=534.0, lockup_w=300.0,
                  prog_top=376.0, prog_icon=44.0, prog_gap=12.0, prog_x=(56.0, None),  # 2nd x from where_prog_x() (round 4)
                  prog_kind=14, prog_name=16),
    # round 3, new slide after 3: GA4GH Driver Project
    "ga4gh": dict(fig_x=56.0, fig_y=110.0, fig_h=322.0, credit=12, col_x=520.0, col_w=319.0,
                  logo_y=118.0, logo_w=210.0, quote=16, quote_top=196.0, points=16,
                  points_top=330.0),
    # slide 3: ELIXIR's slide 31, Cloud (WP4) outlined: fractions of the diagram image (measured)
    "wp4_outline": dict(l=11 / 522, t=3 / 240, r=90 / 522, b=95 / 240, colour=ORANGE, width=2.5),
    # slide 4: divider (template white box at x 0-431, y 93-251)
    "divider": dict(x=29.0, top=93.0, bottom=251.0, w=382.0, mission=28, vision=20,
                    vision_top=432.0),  # vision bottom left, where the template's motif leaves the background clear
    # slide 5: commitments, 2 x 2
    "commit": dict(cols=(56.0, 488.0), row_pitch=142.0, icon=56.0, gap=18.0, title=28, qual=20),
    # slide 6: toolkit
    "toolkit": dict(header=14, header_spc=1.0, icon=32.0, icon_gap=12.0, cap=20, iface=16,
                    rows=(214.0, 288.0), aux_icon=24.0, aux_gap=12.0, aux_pitch=37.0, chip=40.0,
                    chip_gap=12.0, pad=CARD_P, fill=1.0, plug=18),
    # slide 7: trust
    "trust": dict(band_top=174.0, band_bot=322.0, narrow=0.5, icon=40.0, icon_gap=12.0, head=22,
                  det=16, pad=24.0, button_h=30.0, button_gap=14.0,
                  text_dy=4.75),  # round 4: text ink block centred on the icon, measured in Google's export  # button under step 1, on the band
    # slide 8: testbed
    "testbed": dict(inset=40.0, t=44.0, cyc=196.0, label=20, hop=16, label_gap=10.0, chip=40.0,
                    chip_gap=6.0, chips_gap=12.0, button_h=30.0, arrow_w=2.2, arrow_hd=8.0,
                    stop_gap=10.0),
    # slide 9: running today (Two Content)
    "map": dict(x=56.0, y=118.0, w=412.0, h=300.0, extent=(-11.0, 36.0, 32.0, 63.0), label=14),
    "figures": dict(x=520.0, num=54, lab=20, pitch=92.0),
    # slide 10: federation status
    "wheel": dict(cx=480.0, cy=264.0, r0=66.0, r1=112.0, r2=121.0, list_gap=30.0, group=18,
                  item=14, item_pitch=24.0, square=12.0, upper=148.0, lower=300.0, legend_y=414.0,
                  legend_sq=16.0, legend_gap=4.0, centre=16, centre2=14),
    # slide 11: call to action
    "cta": dict( bubble_h=44.0, bubble_pad=14.0, tail=16.0, quote=22, icon=72.0,
                qr=104.0, qr_gap=16.0, verb=28, verb_gap=8.0, icon_gap=6.0),
    # slide 12: acknowledgements
    # round 3: three rows (4, 3, 3), logos further apart; CSC, Athena RC and IIAP NAS RA 20 % larger
    # (round-1 answer 4); the funding footer moves to the slide's footer area
    "ack": dict(card=(56.0, 146.0, 848.0, 290.0), pad=22.0, cols=5, rows=(0.3, 0.7), logo_h=40.0,
                max_w=145.0, funding_top=380.0, funding_h=40.0, funding_gap=16.0, funding=12,
                row_split=(4, 3, 3), row_y=(194.0, 291.0, 388.0), col_pitch=200.0,
                enlarge={"ack-csc": 1.2, "ack-athena-rc": 1.2, "ack-iiap-nas-ra": 1.2},
                footer_cy=494.0),
    # slide 13: thank you
    "final": dict(contact_size=18, contact_top=318.0, right=945.0, wordmark_w=180.0,
                  wordmark=(280.0, 432.0)),  # left, vertical centre: beside the template's ELIXIR logo
    # round 3: the EOC lockup replaces the template's ELIXIR logo; its ELIXIR part sits exactly
    # where the template's logo was (ink 62.07, 351.98, 200.31 x 150.96 pt). Lockup ink measured at
    # 600 dpi: whole 788-7758 x 221-2142 px, ELIXIR part 788-3093 x 302-2039 px
    "final_lockup": dict(elixir=(62.071, 351.984, 200.312), lockup_px=(788, 221, 7758, 2142),
                         elixir_px=(788, 302, 3093, 2039)),
}


def final_lockup_geom() -> tuple[float, float, float, float]:
    """(x, y, w, h) of the lockup so that its ELIXIR part matches the template's ELIXIR logo."""
    g = L["final_lockup"]
    ex, ey, ew = g["elixir"]
    lx0, ly0, lx1, ly1 = g["lockup_px"]
    ex0, ey0, ex1, _ = g["elixir_px"]
    s = ew / (ex1 - ex0)
    return ex - (ex0 - lx0) * s, ey - (ey0 - ly0) * s, (lx1 - lx0) * s, (ly1 - ly0) * s


# Third-party files in the logo folder (EOC_LOGO_DIR), named in build/logos.toml. Round 3.
GENXT_FIXED = str(logopaths.resolve("svg", "partners/genxt.logo.svg", must_exist=False))
GENXT_INK = (22, 13, 513, 134, 520, 150)  # drawn area in its 520 x 150 viewBox (Inkscape render)
GA4GH_FIGURE = logopaths.resolve("png", "Network-of-standards_Story-so-Far-copy.png", must_exist=False)
PROGRAMME_PPTX = logopaths.resolve("template", "elixir-programme-icons", must_exist=False)
# ELIXIR Tier "Technology" and Priority Area "Federated service delivery": media in the pptx
PROGRAMME_ICONS = {"tier-technology": "ppt/media/image6.png",
                   "priority-federated-service-delivery": "ppt/media/image13.png"}


def ext_svg_ratio(path: str) -> float:
    """Width / height of the drawn area of an SVG outside the logo folder (GENXT only)."""
    x0, y0, x1, y1, _, _ = GENXT_INK
    return (x1 - x0) / (y1 - y0)

# Partner logos for the acknowledgements, in the playbook's order: (asset name, source, kind)
PARTNERS = [
    ("ack-csc", "partners/csc.svg", "svg"),
    ("ack-cerit-sc", "partners/cerit-sc.svg", "svg"),
    ("ack-bih", "partners/bih.svg", "svg"),
    ("ack-athena-rc", "partners/athena-rc-logo.svg", "svg"),
    ("ack-life-science-ri", "elsri_logo-wosub.png", "png"),
    ("ack-ga4gh", "partners/ga4gh.svg", "svg"),
    ("ack-nebius", "partners/NEBIUS-outline-deep-blue.svg", "svg"),
    ("ack-jan-digitrust", "partners/jan-digitrust-logo-full.svg", "svg"),
    ("ack-genxt", GENXT_FIXED, "svg-ext"),  # round 3: the fixed SVG
    ("ack-iiap-nas-ra", "iiap_nas_ra_logo.png", "png"),
]

# --- Deck-only words (wording.md, "Deck-only lines"; the rest comes from flyer.py / poster.py) ---
POSITIONING = "A service of the ELIXIR Compute Platform · GA4GH Driver Project"
MISSION = "Blueprints for standards-based compute federation in the life sciences."
WHY_HEAD = "Data can’t move. Analyses can."
WHY_SUB = "Privacy, law and size keep life science data where it is."
WHERE_HEAD = "Where we sit"
COMMIT_HEAD = "Our commitments"  # (playbook)
TOOLKIT_HEADERS = ("Core services", "Auxiliary tooling", "Standard families")
PROOF_HEAD = "Running today"
STATUS_HEAD = "Federation status"
CENTRE = ("Federation", "of federations")
JOIN_HEAD = "Build the federation with us"
DEMO = "[Live demo]"
THANKS = "Thank you"
ACK_HEAD = "Acknowledgements"
SPEAKER, EVENT = "Speaker name", "Event · date"  # filled in before presenting (playbook checks)

NOTES = {
    1: "Who we are in one breath: a service of the ELIXIR Compute Platform, and a GA4GH Driver Project.",
    2: "The problem: sensitive data stays where it is, so analyses must travel to it.",
    3: "We are WP4, Cloud, of the ELIXIR Compute Platform.",
    4: "Mission and vision: blueprints others adopt; data owners always stay in control.",
    5: "Four commitments: permissive open source, open standards, no vendor lock-in, ready for agents.",
    6: "Not a product list: capabilities behind GA4GH interfaces; swap any part for your own.",
    7: "One login through LS Login, restrictive policies, owner-only by default; each hop can only "
       "narrow what the user may do.",
    8: "The Testbed: from the portal through workflow engines and the task gateway to Nodes in "
       "academic and commercial clouds.",
    "demo": "Live demo, for longer talks; hidden in the 8–10 min version.",
    9: "What runs today: Finland, Germany and the Czech Republic, plus JAN DIGITRUST on Nebius; the "
       "Netherlands and Greece are onboarding.",
    10: "How far federation goes today, area by area; darker means more integrated.",
    11: "Three ways in: deploy your own, plug your service in, run your analysis.",
    12: "Thanks and contact.",
    13: "Thanks and contact.",
}

# Template layouts by the playbook's names; the template's export renamed some (Google Slides).
LAYOUTS = {
    "Title slide ELIXIR": ("Title slide ELIXIR",),
    "Title and Content": ("Title and Content", "OBJECT"),
    "Two Content": ("Two Content", "TWO_OBJECTS"),
    "Divider slide": ("Divider slide",),
    "FINAL SLIDE – ELIXIR - Thank you": ("FINAL SLIDE – ELIXIR - Thank you", "Title slide ELIXIR_1"),
}


# =================================================================================================
# Measuring
# =================================================================================================
def tw(s: str, size: float, weight: int = 400, italic: bool = False) -> float:
    """Width of `s` in pt (Open Sans)."""
    return kit.text_width(s, size, weight, italic) / PT


def tw_spaced(s: str, size: float, weight: int, spc: float) -> float:
    return tw(s, size, weight) + spc * (len(s) - 1)


def tw_hand(s: str, size: float) -> float:
    return kit.path_text(0, 0, s, size, "patrickhand")[1] / PT


def snap(v: float) -> float:
    """Round a graphic size to whole pixels at DPI."""
    return round(v * DPI / 72) * 72 / DPI


# =================================================================================================
# Derived geometry (shared with deck_assets.py)
# =================================================================================================
def testbed_geom() -> dict:
    g = L["testbed"]
    x, y, w, h = CARD
    nw = (w - 2 * CARD_P - 2 * g["inset"]) / 4
    centres = [x + CARD_P + g["inset"] + nw * (i + 0.5) for i in range(4)]
    t = g["t"]
    png = (x + CARD_P, g["cyc"] - t / 2 - 6, snap(w - 2 * CARD_P), snap(t + 12))
    label_top = g["cyc"] + t / 2 + g["label_gap"]
    chip_cy = label_top + g["label"] * LH + g["chips_gap"] + g["chip"] / 2
    arrows = []
    for i in range(3):
        x1, x2 = centres[i] + t / 2 + g["stop_gap"], centres[i + 1] - t / 2 - g["stop_gap"]
        cut = (x2 - x1) * 0.1  # 80 % of the free length, as on the poster
        arrows.append((x1 + cut, x2 - cut))
    return dict(centres=centres, t=t, png=png, label_top=label_top, chip_cy=chip_cy, arrows=arrows)


def chip_row_w(n: int) -> float:
    g = L["testbed"]
    return snap(n * g["chip"] + (n - 1) * g["chip_gap"])


def map_obj(x: float = 0.0, y: float = 0.0) -> Map:
    g = L["map"]
    return Map(x, y, g["w"], g["h"], extent=g["extent"])


def where_prog_x() -> tuple[float, float]:
    """Slide 3: x of the Tier and Priority Area icons. Round 4: the gap between the Tier
    label and the Priority Area icon is one icon width, so the pair doesn't suggest an alignment
    with the schema above; the pair stays left-aligned with the content."""
    g = L["where"]
    x0 = g["prog_x"][0]
    kind, name = "ELIXIR Tier", "Technology"
    tier_w = max(tw(kind, g["prog_kind"]), tw(name, g["prog_name"], 700))
    return x0, round(x0 + g["prog_icon"] + g["prog_gap"] + tier_w + g["prog_icon"], 2)


def trust_geom() -> dict:
    g = L["trust"]
    x, y, w, h = CARD
    bx, bw = x + CARD_P, snap(w - 2 * CARD_P)
    hl = (g["band_bot"] - g["band_top"]) / 2
    return dict(bx=bx, bw=bw, top=g["band_top"], hl=hl, hr=hl * g["narrow"], cy=g["band_top"] + hl)


# =================================================================================================
# pptx helpers
# =================================================================================================
def _pptx():
    from pptx import Presentation
    from pptx.dml.color import RGBColor
    from pptx.enum.shapes import MSO_CONNECTOR, MSO_SHAPE
    from pptx.enum.text import MSO_ANCHOR, MSO_AUTO_SIZE, PP_ALIGN
    from pptx.util import Pt
    return Presentation, RGBColor, MSO_CONNECTOR, MSO_SHAPE, MSO_ANCHOR, MSO_AUTO_SIZE, PP_ALIGN, Pt


(Presentation, RGBColor, MSO_CONNECTOR, MSO_SHAPE, MSO_ANCHOR, MSO_AUTO_SIZE, PP_ALIGN,
 Pt) = _pptx()
ALIGN = {"l": PP_ALIGN.LEFT, "c": PP_ALIGN.CENTER, "r": PP_ALIGN.RIGHT}
WEIGHT_FACE = {400: ("Open Sans", False), 600: ("Open Sans SemiBold", False), 700: ("Open Sans", True)}
PLACED: list[tuple[int, str, float, float, float, float]] = []  # slide, asset, x, y, w, h
CHECKS: list[str] = []


# Small print on slides: the poster's muted grey is ~2.9:1 on the slide background; this one is
# ~4.6:1 (WCAG AA for small text), so it projects (13 Dec 2026).
MUTED = "#68747C"


def rgb(hexs: str) -> RGBColor:
    return RGBColor.from_string(hexs.lstrip("#").upper())


def text_box(slide, x, y, w, lines, size, colour=GREY, weight=400, italic=False, align="l",
             anchor="t", spc=0.0, font=None, h=None, lh=LH, name=None):
    """Native text box, no insets, no autofit, word wrap on. `lines` = list of paragraphs; each
    paragraph is a string or a list of (text, colour, weight) runs. Checks the measured width."""
    n = len(lines)
    h = h if h is not None else n * size * lh + 2
    tb = slide.shapes.add_textbox(Pt(x), Pt(y), Pt(w), Pt(h))
    if name:
        tb.name = name
    tf = tb.text_frame
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    tf.word_wrap = True
    tf.auto_size = MSO_AUTO_SIZE.NONE
    tf.vertical_anchor = {"t": MSO_ANCHOR.TOP, "m": MSO_ANCHOR.MIDDLE, "b": MSO_ANCHOR.BOTTOM}[anchor]
    for i, para in enumerate(lines):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = ALIGN[align]
        p.line_spacing = 1.0
        p.space_before = p.space_after = Pt(0)
        runs = [(para, colour, weight)] if isinstance(para, str) else para
        width = 0.0
        for s, col, wt in runs:
            r = p.add_run()
            r.text = s
            f = r.font
            f.size = Pt(size)
            f.color.rgb = rgb(col)
            f.italic = italic
            if font:
                f.name = font
            else:
                face, bold = WEIGHT_FACE[wt]
                f.name, f.bold = face, bold
            if spc:
                r._r.get_or_add_rPr().set("spc", str(int(round(spc * 100))))
            width += (tw_hand(s, size) if font == "Patrick Hand" else
                      tw_spaced(s, size, wt, spc) if spc else tw(s, size, wt, italic))
        if width > w + 0.01:
            CHECKS.append(f"OVERFLOW {name or ''} '{''.join(r[0] for r in runs)}' {width:.1f} > {w:.1f}")
    return tb


def text_at(slide, x, y_top, lines, size, colour=GREY, weight=400, italic=False, align="l",
            spc=0.0, font=None, slack=1.06, name=None, lh=LH):
    """Text box sized to its widest line (+6 %); `x` is the left, centre or right edge by `align`."""
    def width(p):
        runs = [(p, colour, weight)] if isinstance(p, str) else p
        if font == "Patrick Hand":
            return sum(tw_hand(s, size) for s, _, _ in runs)
        return sum(tw_spaced(s, size, wt, spc) if spc else tw(s, size, wt, italic) for s, _, wt in runs)
    w = max(width(p) for p in lines) * slack + 2
    left = x if align == "l" else x - w / 2 if align == "c" else x - w
    return text_box(slide, left, y_top, w, lines, size, colour, weight, italic, align, spc=spc,
                    font=font, name=name, lh=lh)


def cap_top(y_cap_centre: float, size: float, asc: float = ASC, cap: float = CAP) -> float:
    """Box top so that the cap height of the first line is centred on `y_cap_centre`."""
    return y_cap_centre - (asc - cap / 2) * size


def picture(slide, n, name, x, y, anchor="tl", alt=None):
    """Place out/deck-assets/<name>.png at its pixel size (DPI); returns (x, y, w, h)."""
    from PIL import Image
    f = ASSETS / f"{name}.png"
    with Image.open(f) as im:
        pw, ph = im.size
    w, h = pw * 72 / DPI, ph * 72 / DPI
    if "c" in anchor:
        x -= w / 2
    if "r" in anchor:
        x -= w
    if "m" in anchor:
        y -= h / 2
    if "b" in anchor:
        y -= h
    pic = slide.shapes.add_picture(str(f), Pt(x), Pt(y), Pt(w), Pt(h))
    pic.name = name
    if alt:
        pic._element.nvPicPr.cNvPr.set("descr", alt)
    PLACED.append((n, name, x, y, w, h))
    return x, y, w, h


def rect(slide, x, y, w, h, fill, r=0.0, line=None, line_w=0.0, name=None):
    shp = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE if r else MSO_SHAPE.RECTANGLE,
                                 Pt(x), Pt(y), Pt(w), Pt(h))
    if r:
        shp.adjustments[0] = r / min(w, h)
    if fill:
        shp.fill.solid()
        shp.fill.fore_color.rgb = rgb(fill)
    else:
        shp.fill.background()
    if line:
        shp.line.color.rgb = rgb(line)
        shp.line.width = Pt(line_w)
    else:
        shp.line.fill.background()
    no_style(shp)
    if name:
        shp.name = name
    return shp


def no_style(shp):
    """Drop the theme style reference (LibreOffice and Slides draw its shadow)."""
    from pptx.oxml.ns import qn
    st = shp._element.find(qn("p:style"))
    if st is not None:
        shp._element.remove(st)


def vline(slide, x, y1, y2, colour, w=0.75):
    c = slide.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, Pt(x), Pt(y1), Pt(x), Pt(y2))
    c.line.color.rgb = rgb(colour)
    c.line.width = Pt(w)
    no_style(c)
    return c


def card(slide, h=None):
    x, y, w, h0 = CARD
    return rect(slide, x, y, w, h if h is not None else h0, ROYAL, r=CARD_R, name="card")


def card_h_for(last_ink: float, line: float) -> tuple[float, float]:
    """Card height that fits its content with the poster's padding: the bottom line's cap top sits
    CARD_P below the last content ink, its descender CARD_P above the card's edge. Returns
    (card height, bottom-line box top)."""
    cap_top_ = last_ink + CARD_P
    base = cap_top_ + CAP * line
    return base + DESC * line + CARD_P - CARD[1], base - ASC * line


def layout(prs, name):
    for alias in LAYOUTS[name]:
        for lay in prs.slide_layouts:
            if lay.name == alias:
                return lay
    raise KeyError(name)


def new_slide(prs, layout_name, title=None, keep=(0,)):
    s = prs.slides.add_slide(layout(prs, layout_name))
    for ph in list(s.placeholders):
        if ph.placeholder_format.idx not in keep:
            ph._element.getparent().remove(ph._element)
    if title is not None:
        s.shapes.title.text = title
    return s


def subtitle(slide, s):
    text_box(slide, X0, SUB_TOP, X1 - X0, [s], SIZE["sub"], GREY, name="subtitle")


def notes(slide, key):
    slide.notes_slide.notes_text_frame.text = NOTES[key]


def drop_template_slides(prs):
    lst = prs.slides._sldIdLst
    for sld in list(lst):
        prs.part.drop_rel(sld.rId)
        lst.remove(sld)


# =================================================================================================
# Slides
# =================================================================================================
def s1_title(prs, n):
    s = new_slide(prs, "Title slide ELIXIR", keep=(1, 2))
    g = L["title_lockup"]
    x, y, w, h = picture(s, n, "lockup-title", g["right"], g["top"], "tr", alt="ELIXIR On-Cloud")
    gp = L["title_positioning"]
    text_at(s, gp["right"], y + h + gp["gap"], [POSITIONING], gp["size"], GREY, align="r",
            name="positioning")
    for ph in s.placeholders:  # template look: speaker in grey, event small and muted
        ph.text = SPEAKER if ph.placeholder_format.idx == 2 else EVENT
        if ph.placeholder_format.idx == 1:
            r = ph.text_frame.paragraphs[0].runs[0]
            r.font.color.rgb = rgb(MUTED)
            r.font.size = Pt(SIZE["label"])
    notes(s, n)


def s2_why(prs, n):
    s = new_slide(prs, "Title and Content", WHY_HEAD)
    subtitle(s, WHY_SUB)
    g = L["why"]
    picture(s, n, "why-analyses-travel", g["x"], g["y"],
            alt="One analysis travels to four sites; the data stays at each site")
    notes(s, n)


def s3_where(prs, n):
    """Copy slide 31 of ELIXIR's standard slides (Nov 2026) with all parts, scaled to 16:9 960 pt."""
    from pptx.oxml.ns import qn
    src = Presentation(str(logopaths.template("elixir-standard-slides-2026-11")))
    k = prs.slide_width / src.slide_width
    ss = src.slides[ELIXIR_STD_SLIDE - 1]
    s = prs.slides.add_slide(layout(prs, "Title and Content"))
    for ph in list(s.placeholders):
        ph._element.getparent().remove(ph._element)
    tree = s.shapes._spTree
    pic_box = None
    for el in ss.shapes._spTree.iterchildren():
        if el.tag in (qn("p:nvGrpSpPr"), qn("p:grpSpPr")):
            continue
        el = copy.deepcopy(el)
        for tag in ("a:off", "a:chOff"):
            for o in el.iter(qn(tag)):
                o.set("x", str(round(int(o.get("x")) * k)))
                o.set("y", str(round(int(o.get("y")) * k)))
        for tag in ("a:ext", "a:chExt"):
            for o in el.iter(qn(tag)):
                if o.get("cx") is not None:
                    o.set("cx", str(round(int(o.get("cx")) * k)))
                    o.set("cy", str(round(int(o.get("cy")) * k)))
        for node in el.iter():
            if node.tag in (qn("a:rPr"), qn("a:endParaRPr"), qn("a:defRPr")) and node.get("sz"):
                node.set("sz", str(int(round(int(node.get("sz")) * k / 50) * 50)))
            if node.tag == qn("a:spcPts") and node.get("val"):
                node.set("val", str(int(round(int(node.get("val")) * k))))
        for blip in el.iter(qn("a:blip")):
            rid = blip.get(qn("r:embed"))
            blob = ss.part.related_part(rid).blob
            _, new_rid = s.part.get_or_add_image_part(io.BytesIO(blob))
            blip.set(qn("r:embed"), new_rid)
            off, ext = el.find(".//" + qn("a:off")), el.find(".//" + qn("a:ext"))
            pic_box = [int(off.get("x")), int(off.get("y")), int(ext.get("cx")), int(ext.get("cy"))]
        ph = el.find(".//" + qn("p:ph"))
        if ph is not None and ph.get("type") == "title":
            runs = el.findall(".//" + qn("a:r"))
            runs[0].find(qn("a:t")).text = WHERE_HEAD
            for r in runs[1:]:
                r.getparent().remove(r)
        tree.append(el)
    # keep the diagram frame and the text box out of the logo corner: scale the picture about its
    # top-left so its right edge ends at the corner's x; the text box ends there too (texts unchanged)
    emu = 12700
    lim = int(LOGO_CORNER[0] * emu) - emu
    for el in tree.iterchildren():
        off, ext = el.find(".//" + qn("a:off")), el.find(".//" + qn("a:ext"))
        if off is None or ext is None or ext.get("cx") is None:
            continue
        x0, cx_, cy_ = int(off.get("x")), int(ext.get("cx")), int(ext.get("cy"))
        if x0 + cx_ <= lim:
            continue
        if el.find(".//" + qn("a:blip")) is not None:
            f = (lim - x0) / cx_
            ext.set("cx", str(lim - x0))
            ext.set("cy", str(round(cy_ * f)))
            pic_box = [x0, int(off.get("y")), lim - x0, round(cy_ * f)]
        else:
            ext.set("cx", str(lim - x0))
    # orange outline around the Cloud (WP4) part of the diagram (an image)
    g = L["wp4_outline"]
    px, py, pw, ph_ = (v / 12700 for v in pic_box)
    rect(s, px + g["l"] * pw, py + g["t"] * ph_, (g["r"] - g["l"]) * pw, (g["b"] - g["t"]) * ph_,
         None, r=6.0, line=g["colour"], line_w=g["width"], name="wp4-outline")
    notes(s, n)


def s4_divider(prs, n):
    s = new_slide(prs, "Divider slide", keep=())
    g = L["divider"]
    # break before "in the life sciences", as on the poster; largest size <= g["mission"] that fits
    head, tail = MISSION.split(" in the ")
    lines = kit.wrap(head, 99, g["w"] * PT, 700)
    size = g["mission"]
    while True:
        lines = kit.wrap(head, size, g["w"] * PT, 700) + ["in the " + tail]
        if len(lines) <= 3 and all(tw(l, size, 700) <= g["w"] for l in lines):
            break
        size -= 1
    h = len(lines) * size * LH
    top = (g["top"] + g["bottom"]) / 2 - h / 2
    text_box(s, g["x"], top, g["w"], lines, size, ROYAL, 700, name="mission")
    text_at(s, g["x"], g["vision_top"], VISION, g["vision"], ON_DARK, name="vision")
    notes(s, n)


def s5_commitments(prs, n):
    s = new_slide(prs, "Title and Content", COMMIT_HEAD)
    g = L["commit"]
    top = sum(BODY_Y) / 2 - (g["row_pitch"] + g["icon"]) / 2  # group centred in the body area
    for i, (ic, title, qual) in enumerate(COMMITMENTS):
        x, y = g["cols"][i % 2], top + (i // 2) * g["row_pitch"]
        picture(s, n, f"commit-{ic}", x, y, alt=title)
        tx = x + g["icon"] + g["gap"]
        # title and qualifier block centred on the icon
        blk = g["title"] * CAP + 12 + g["qual"] * ASC
        ctop = y + g["icon"] / 2 - blk / 2
        text_at(s, tx, ctop - (ASC - CAP) * g["title"], [title], g["title"], ROYAL, 600, name=title)
        text_at(s, tx, ctop + g["title"] * CAP + 12 - (ASC - CAP) * g["qual"] - 1, [qual], g["qual"],
                GREY, name=qual)
    notes(s, n)


def toolkit_geom() -> dict:
    g = L["toolkit"]
    x, y, w, h = CARD
    px = x + g["pad"]
    rw = tw("Run workflows", g["cap"], 600)
    as_ = tw("Access services", g["cap"], 600)
    head_w = [tw_spaced(t.upper(), g["header"], 700, g["header_spc"]) for t in TOOLKIT_HEADERS]
    aux_w = max(g["aux_icon"] + g["aux_gap"] + max(tw(t, g["cap"], 600) for _, t in AUXILIARY),
                head_w[1])
    chips = [chip_w("chip-ga4gh"), chip_w("chip-openid")]
    std_w = max(chips + [head_w[2]])
    text_dx = g["icon"] + g["icon_gap"]
    fixed = text_dx + rw + text_dx + as_ + aux_w + std_w
    gap = g["fill"] * (x + w - g["pad"] - px - fixed) / 5
    col1 = px + text_dx + rw + gap
    s1 = col1 + text_dx + as_ + gap
    ax = s1 + gap
    s2 = ax + aux_w + gap
    sx = s2 + gap
    return dict(px=px, col1=col1, s1=s1, ax=ax, s2=s2, sx=sx, text_dx=text_dx)


def chip_w(name: str) -> float:
    from PIL import Image
    with Image.open(ASSETS / f"{name}.png") as im:
        return im.size[0] * 72 / DPI


def s6_toolkit(prs, n):
    s = new_slide(prs, "Title and Content", PILLARS[0][0])
    subtitle(s, PILLARS[0][1])
    g = L["toolkit"]
    t = toolkit_geom()
    last = g["rows"][1] - 3 + g["cap"] * LH - 2 + (ASC + DESC) * g["iface"]  # "Service Registry" ink
    last = max(last, g["rows"][1] + g["icon"] + 4)
    h, plug_top = card_h_for(last, g["plug"])
    card(s, h)
    x, y, w, _ = CARD
    head_top = y + CARD_P - (ASC - CAP) * g["header"]
    head_cap = y + CARD_P
    for hx, label in zip((t["px"], t["ax"], t["sx"]), TOOLKIT_HEADERS):
        text_at(s, hx, head_top, [label.upper()], g["header"], ON_DARK_MUTED, 700, spc=g["header_spc"],
                name=label)
    for i, (cat, ic, capn, iface) in enumerate(CORE):
        cx = t["px"] if i % 2 == 0 else t["col1"]
        cy = g["rows"][i // 2]
        picture(s, n, f"toolkit-{ic}", cx, cy, alt=capn)
        col = TEAL if cat == "compute" else ORANGE
        tx = cx + t["text_dx"]
        text_at(s, tx, cy - 3, [capn], g["cap"], "#FFFFFF", 600, name=capn)
        text_at(s, tx, cy - 3 + g["cap"] * LH - 2, [iface], g["iface"], col, 700, name=iface)
    for i, (ic, item) in enumerate(AUXILIARY):
        ay = g["rows"][0] + i * g["aux_pitch"]
        picture(s, n, f"toolkit-{ic}", t["ax"], ay, alt=item)
        text_at(s, t["ax"] + g["aux_icon"] + g["aux_gap"], cap_top(ay + g["aux_icon"] / 2, g["cap"]),
                [item], g["cap"], ON_DARK, 600, name=item)
    cy = g["rows"][0]
    for name in ("chip-ga4gh", "chip-openid"):
        _, _, _, ch = picture(s, n, name, t["sx"], cy,
                              alt="GA4GH" if "ga4gh" in name else "OpenID Foundation")
        cy += ch + g["chip_gap"]
    bottom = g["rows"][1] + g["icon"] + 4
    for lx in (t["s1"], t["s2"]):
        vline(s, lx, head_cap, bottom, ON_DARK_MUTED)
    text_at(s, t["px"], plug_top, [PLUG_IN], g["plug"], "#FFFFFF", 600, italic=True,
            name="plug-in")
    notes(s, n)


def trust_steps_x() -> list[float]:
    g = L["trust"]
    tg = trust_geom()
    widths = [g["icon"] + g["icon_gap"] + max(tw(hd, g["head"], 700), tw(det, g["det"]))
              for _, hd, det in TRUST_STEPS]
    free = tg["bw"] - 2 * g["pad"] - sum(widths)
    gap = free / 2
    xs, cur = [], tg["bx"] + g["pad"]
    for wd in widths:
        xs.append(cur)
        cur += wd + gap
    return xs


def s7_trust(prs, n):
    s = new_slide(prs, "Title and Content", PILLARS[1][0])
    subtitle(s, PILLARS[1][1])
    g = L["trust"]
    card(s, g["band_bot"] + CARD_P - CARD[1])
    tg = trust_geom()
    picture(s, n, "trust-band", tg["bx"], tg["top"] - (snap(2 * tg["hl"]) - 2 * tg["hl"]) / 2)
    cy = tg["cy"]
    blk = g["head"] * CAP + 10 + g["det"] * ASC  # head cap top .. detail baseline
    for (ic, hd, det), sx in zip(TRUST_STEPS, trust_steps_x()):
        picture(s, n, f"trust-{ic}", sx, cy - g["icon"] / 2, alt=hd)
        tx = sx + g["icon"] + g["icon_gap"]
        ctop = cy - blk / 2 + g["text_dy"]
        text_at(s, tx, ctop - (ASC - CAP) * g["head"], [hd], g["head"], ROYAL, 700, name=hd)
        text_at(s, tx, ctop + g["head"] * CAP + 10 - (ASC - CAP) * g["det"] - 2, [det], g["det"],
                GREY, name=det)
    # round 3: no LS Login button here (it stays on the Testbed slide, as on flyer and poster)
    notes(s, n)


def s8_testbed(prs, n):
    s = new_slide(prs, "Title and Content", PILLARS[2][0])
    subtitle(s, PILLARS[2][1])
    g = L["testbed"]
    tg = testbed_geom()
    h, line_top = card_h_for(tg["chip_cy"] + g["chip"] / 2, 18)
    card(s, h)
    px, py, _, _ = tg["png"]
    picture(s, n, "testbed-chain", px, py, alt="Portal, Orchestrators, Task gateway, Nodes, linked by arrows")
    for (ic, lab, _), cx in zip(CHAIN, tg["centres"]):
        text_at(s, cx, tg["label_top"], [lab], g["label"], "#FFFFFF", 600, align="c", name=lab)
    for (x1, x2), hop in zip(tg["arrows"], HOPS):
        base = L["testbed"]["cyc"] - 7
        text_at(s, (x1 + x2) / 2, base - ASC * g["hop"], [hop], g["hop"], TEAL, 700, align="c",
                name=f"hop-{hop}")
    cyy = tg["chip_cy"]
    picture(s, n, "testbed-orchestrators", tg["centres"][1], cyy, "cm",
            alt="Nextflow, Snakemake, WDL, NVIDIA FLARE")
    picture(s, n, "testbed-nodes", tg["centres"][3], cyy, "cm", alt="Kubernetes, OpenShift, Nebius")
    picture(s, n, "ls-login-button", tg["centres"][0], cyy, "cm", alt="LS Login")
    text_at(s, CARD[0] + CARD_P, line_top, [TESTBED_LINE], 18, "#FFFFFF", 600,
            italic=True, name="testbed-line")
    notes(s, n)


def map_labels() -> list[tuple[str, list[str], float, float, str]]:
    """(kind, lines, x, y_top, align) of each site label, placed as on the poster (scaled)."""
    g = L["map"]
    m = map_obj(g["x"], g["y"])
    k = g["w"] / 222.0  # poster map width in mm -> deck pt
    size = g["label"]
    lead = size * LH
    out = []
    for lon, lat, lines, kind in SITES:
        qx, qy = m.xy(lon, lat)
        n_ = len(lines)
        if lon < 3:        # France: left of its pin, below the Netherlands label
            out.append((kind, lines, qx - 7 * k, cap_top(qy, size) , "r"))
        elif lon < 6:      # Netherlands: left of the pin, above the France label
            out.append((kind, lines, qx - 7 * k, qy - 1.6 * k - n_ * lead + (LH - ASC) * size, "r"))
        elif lat < 40:     # Greece: left of the pin
            out.append((kind, lines, qx - 7 * k, qy - 1.6 * k - ASC * size, "r"))
        elif lat < 51:     # Czech Republic: below its pin
            out.append((kind, lines, qx - 10 * k, qy + 6 * k, "l"))
        elif lat > 58:     # Finland: left of the pin
            out.append((kind, lines, qx - 7 * k, cap_top(qy, size), "r"))
        else:              # Germany: right of the pin
            out.append((kind, lines, qx + 7 * k, cap_top(qy, size), "l"))
    return out


def s9_running(prs, n):
    s = new_slide(prs, "Two Content", PROOF_HEAD)
    ref = layout(prs, "Title and Content").placeholders[0]  # same title position as other slides
    t_ = s.shapes.title
    t_.left, t_.top, t_.width, t_.height = ref.left, ref.top, ref.width, ref.height
    g = L["map"]
    picture(s, n, "running-map", g["x"], g["y"],
            alt="Map of Europe with the Nodes in Finland, Germany, the Czech Republic and France")
    for kind, lines, lx, ly, al in map_labels():
        text_at(s, lx, ly, lines, g["label"], "#FFFFFF", 600, align=al, name=lines[0])
    f = L["figures"]
    blk = 2 * f["pitch"] + f["num"] * CAP + 8 + f["lab"] * ASC
    top0 = g["y"] + g["h"] / 2 - blk / 2
    for i, (num, lab) in enumerate(FIGURES):
        ct = top0 + i * f["pitch"]
        text_at(s, f["x"], ct - (ASC - CAP) * f["num"], [num], f["num"], DARK_TEAL, 700, name=num)
        text_at(s, f["x"], ct + f["num"] * CAP + 8 - (ASC - CAP) * f["lab"] - 1, [lab], f["lab"],
                GREY, 600, name=lab)
    text_at(s, f["x"], g["y"] + g["h"] - ASC * SIZE["small"], [AS_OF], SIZE["small"], MUTED,
            name="as-of")
    notes(s, n)


def s10_status(prs, n):
    s = new_slide(prs, "Title and Content", STATUS_HEAD)
    g = L["wheel"]
    cx, cy = g["cx"], g["cy"]
    picture(s, n, "status-wheel", cx, cy, "cm",
            alt="Federation wheel: four groups of three areas, shaded by integration level")
    text_at(s, cx, cy - 2 - ASC * g["centre"], [CENTRE[0]], g["centre"], ROYAL, 700, align="c",
            name="centre1")
    text_at(s, cx, cy + 2 + (CAP - ASC) * g["centre2"] + 4, [CENTRE[1]], g["centre2"], MUTED,
            align="c", name="centre2")
    for gi, (gname, items) in enumerate(WHEEL_GROUPS):
        right = gi in (0, 1)
        lx = cx + g["r2"] + g["list_gap"] if right else cx - g["r2"] - g["list_gap"]
        al = "l" if right else "r"
        gy = g["upper"] if gi in (0, 3) else g["lower"]
        text_at(s, lx, gy, [gname], g["group"], ROYAL, 700, align=al, name=gname)
        for i, (iname, lvl) in enumerate(items):
            iy = gy + g["group"] * LH + 6 + i * g["item_pitch"]  # item box top
            sqc = iy + (ASC - CAP / 2) * g["item"]
            sq = g["square"]
            sx = lx if right else lx - sq
            picture(s, n, f"level-{lvl}-item", sx, sqc - sq / 2)
            tx = lx + sq + 6 if right else lx - sq - 6
            text_at(s, tx, iy, [iname], g["item"], GREY, 600, align=al, name=iname)
    # legend: the four shades and one line, centred under the wheel
    sq, gp = g["legend_sq"], g["legend_gap"]
    lw = 4 * sq + 3 * gp + 10 + tw(LEVEL_LEGEND, g["item"]) * 1.06 + 2
    lx0 = cx - lw / 2
    for i in range(4):
        picture(s, n, f"level-{i}-legend", lx0 + i * (sq + gp), g["legend_y"])
    text_at(s, lx0 + 4 * sq + 3 * gp + 10, cap_top(g["legend_y"] + sq / 2, g["item"]), [LEVEL_LEGEND],
            g["item"], GREY, name="legend")
    notes(s, n)


def cta_geom() -> list[dict]:
    g = L["cta"]
    bw = max(tw_hand(q, g["quote"]) for _, _, q, _ in PERSONAS) + 2 * g["bubble_pad"]
    grp_w = g["icon"] + g["qr_gap"] + g["qr"]
    out = []
    for i, (key, _, quote, verb) in enumerate(PERSONAS):
        cx = X0 + (X1 - X0) * (i + 0.5) / 3
        gx = cx - grp_w / 2
        total = g["bubble_h"] + g["tail"] + g["icon_gap"] + g["qr"] + g["verb_gap"] + g["verb"] * LH
        by = sum(BODY_Y) / 2 - total / 2  # group centred in the body area
        tip_y = by + g["bubble_h"] + g["tail"]
        icon_top = tip_y + g["icon_gap"]
        out.append(dict(key=key, quote=quote, verb=verb, bx=cx - bw / 2, by=by, bw=bw,
                        tip=(gx + g["icon"] / 2, tip_y), icon=(gx, icon_top),
                        qr=(gx + g["icon"] + g["qr_gap"], icon_top),
                        verb_top=icon_top + g["qr"] + g["verb_gap"], verb_cx=gx + grp_w / 2))
    return out


def s11_join(prs, n):
    s = new_slide(prs, "Title and Content", JOIN_HEAD)
    g = L["cta"]
    for c in cta_geom():
        bh = g["bubble_h"]
        shp = s.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGULAR_CALLOUT, Pt(c["bx"]), Pt(c["by"]),
                                 Pt(c["bw"]), Pt(bh))
        shp.adjustments[0] = (c["tip"][0] - (c["bx"] + c["bw"] / 2)) / c["bw"]
        shp.adjustments[1] = (c["tip"][1] - (c["by"] + bh / 2)) / bh
        shp.adjustments[2] = 0.16667
        shp.fill.solid()
        shp.fill.fore_color.rgb = rgb(BUBBLE)
        shp.line.fill.background()
        no_style(shp)
        shp.name = f"bubble-{c['key']}"
        tf = shp.text_frame
        tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
        tf.word_wrap = False  # one line; the box is measured for Patrick Hand
        tf.auto_size = MSO_AUTO_SIZE.NONE
        tf.vertical_anchor = MSO_ANCHOR.MIDDLE
        p = tf.paragraphs[0]
        p.alignment = PP_ALIGN.CENTER
        r = p.add_run()
        r.text = c["quote"]
        r.font.name = "Patrick Hand"
        r.font.size = Pt(g["quote"])
        r.font.color.rgb = rgb(ROYAL)
        if tw_hand(c["quote"], g["quote"]) > c["bw"]:
            CHECKS.append(f"OVERFLOW bubble {c['quote']}")
        picture(s, n, f"persona-{c['key']}", *c["icon"], alt=c["verb"])
        picture(s, n, f"qr-{c['key']}", *c["qr"], alt=URLS[c["key"]].replace("https://", ""))
        text_at(s, c["verb_cx"], c["verb_top"], [c["verb"]], g["verb"], ORANGE, 700, align="c",
                name=c["verb"])
    notes(s, n)


def ack_sizes() -> list[tuple[str, float, float]]:
    """Logo sizes: one height for all (optically equal weight); wide wordmarks capped by width."""
    from PIL import Image
    g = L["ack"]
    out = []
    for name, src, kind in PARTNERS:
        if kind == "svg":
            r = kit.logo_ratio(src)
        elif kind == "svg-ext":
            r = ext_svg_ratio(src)
        else:
            with Image.open(logopaths.png(src)) as im:
                r = im.size[0] / im.size[1]
        k = g.get("enlarge", {}).get(name, 1.0)  # round 3: some logos 20 % larger
        h = min(g["logo_h"] * k, g["max_w"] * k / r)
        out.append((name, snap(h * r), snap(h)))
    return out


def ack_positions() -> list[tuple[str, float, float, float, float]]:
    """Round 3: (name, x, y, w, h) of each partner logo, rows of 4, 3, 3 centred on the card."""
    g = L["ack"]
    cx0, _, cw, _ = g["card"]
    mid = cx0 + cw / 2
    sizes = ack_sizes()
    out, i = [], 0
    for row, n in enumerate(g["row_split"]):
        for j in range(n):
            name, w, h = sizes[i]
            cx = mid + (j - (n - 1) / 2) * g["col_pitch"]
            out.append((name, cx - w / 2, g["row_y"][row] - h / 2, w, h))
            i += 1
    return out


def s12_ack(prs, n):
    s = new_slide(prs, "Title and Content", ACK_HEAD)
    g = L["ack"]
    cx_, cy_, cw_, ch_ = g["card"]
    rect(s, cx_, cy_, cw_, ch_, "#FFFFFF", r=CARD_R, name="logo-card")
    # two rows of five on a grid of equal columns, each logo centred in its cell
    col_w = (cw_ - 2 * g["pad"]) / g["cols"]
    for i, (name, w, h) in enumerate(ack_sizes()):
        r, c = divmod(i, g["cols"])
        cx = cx_ + g["pad"] + col_w * (c + 0.5)
        cy = cy_ + ch_ * g["rows"][r]
        picture(s, n, name, cx, cy, "cm", alt=name.removeprefix("ack-").replace("-", " ").upper())
    # footer as on the poster: ELIXIR logo and EU emblem, the funding sentence beside them
    fx, fy, fw, fh = picture(s, n, "funding-logos", X0, g["funding_top"],
                             alt="ELIXIR logo and the EU emblem")
    tx = fx + fw + g["funding_gap"]
    width = X1 - tx
    size = g["funding"]
    head, rest = FUNDING.split(". ", 1)
    from flyer import wrap_words
    lines = wrap_words(head + ".", size, width * PT) + wrap_words(rest, size, width * PT)
    lh = size * 1.25
    top = fy + fh / 2 - (len(lines) * lh) / 2
    tb = text_box(s, tx, top, width, lines, size, MUTED, h=len(lines) * lh + 2, name="funding")
    for p in tb.text_frame.paragraphs:
        p.line_spacing = Pt(lh)  # exact leading, as the poster's 1.25 lines
    notes(s, n)


def s13_final(prs, n):
    s = new_slide(prs, "FINAL SLIDE – ELIXIR - Thank you", THANKS)
    g = L["final"]
    text_at(s, g["right"], g["contact_top"], [CONTACT], g["contact_size"], ROYAL, 600, align="r",
            name="contact")
    # wordmark, not the lockup: the template already shows the ELIXIR logo here
    picture(s, n, "wordmark-final", g["wordmark"][0], g["wordmark"][1], "lm", alt="ELIXIR On-Cloud")
    notes(s, n)


def demo_divider(prs):
    s = new_slide(prs, "Divider slide", keep=())
    g = L["divider"]
    size = 36
    top = (g["top"] + g["bottom"]) / 2 - size * LH / 2
    text_box(s, g["x"], top, g["w"], [DEMO], size, ROYAL, 700, name="demo")
    s._element.set("show", "0")
    notes(s, "demo")


def build() -> Path:
    prs = Presentation(str(logopaths.template("elixir-template-2025")))
    drop_template_slides(prs)
    s1_title(prs, 1)
    s2_why(prs, 2)
    s3_where(prs, 3)
    s4_divider(prs, 4)
    s5_commitments(prs, 5)
    s6_toolkit(prs, 6)
    s7_trust(prs, 7)
    s8_testbed(prs, 8)
    demo_divider(prs)
    s9_running(prs, 9)
    s10_status(prs, 10)
    s11_join(prs, 11)
    s12_ack(prs, 12)
    s13_final(prs, 13)
    # logo corner check on content slides (all but title, dividers and final)
    for n, name, x, y, w, h in PLACED:
        if n not in (1, 4, 13) and x + w > LOGO_CORNER[0] and y + h > LOGO_CORNER[1]:
            CHECKS.append(f"LOGO CORNER slide {n}: {name}")
    prs.save(str(OUT))
    return OUT


if __name__ == "__main__":
    out = build()
    for c in CHECKS:
        print(c)
    print(out, len(PLACED), "pictures")
