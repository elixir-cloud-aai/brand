"""Brand kit overview: two A3 landscape pages (round 2, 12 December 2026).

Page 1: colours, type, icons, network pattern.
Page 2: logos (variants, clear space, usage), integrations strip and matrix.
Writes out/brand-kit-p1.svg and out/brand-kit-p2.svg; render.sh + pdfunite
make out/brand-kit.pdf (two pages, nothing else).
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from kit import *  # noqa: F403
from kit import _logo_src  # noqa: E402

W, H = 420.0, 297.0
M = 18.0
STATUS = "v1.0 · 12 December 2026"  # becomes "v1.0 · <date>" once accepted

# Text sizes (pt): the hex codes match the colour names (review, 12 Dec).
T_TITLE = 26
T_LABEL = 9.5
T_NAME = 10
T_BODY = 8.5
T_SMALL = 8

# Clear space x as a fraction of the logo's drawn height (measured 12 Dec).
CLEAR = {
    "lockup": 0.343,  # ELIXIR "el" (ELIXIR co-branding rule)
    "wordmark": 0.90,  # the power "O" of On-Cloud
    "mark": 0.90,  # the power "O"
}
ICON_GREY = GREY

SWATCHES = [
    (ROYAL, "Royal blue", "#023452", "headings · dark areas · Trust"),
    (GREY, "Grey", "#4D4848", "body text · icons"),
    (ORANGE, "Orange", "#F47D20", "action · highlights · never small text"),
    (TEAL, "Teal", "#2AABBF", "federation · Compute"),
    (OLIVE, "Olive", "#BEBF32", "sparingly"),
    (PAPER, "Paper", "#FAF9F6", "light content areas"),
    (TINT, "Tint", "#EEF2F4", "cards on paper"),
    (MUTED, "Muted", "#8A9BA6", "captions on paper"),
]


def label(x: float, y: float, s: str) -> str:
    return text(x, y, s.upper(), T_LABEL, MUTED, 700, spacing=0.7)


def box(x: float, y: float, w: float, h: float, fill: str = PAPER, line: bool = True) -> str:
    st = f' stroke="{LINE}" stroke-width="0.3"' if line and fill != ROYAL else ""
    return f'<rect x="{x:.2f}" y="{y:.2f}" width="{w:.2f}" height="{h:.2f}" rx="3" fill="{fill}"{st}/>'


def header(page: int) -> str:
    b = [text(M, M + 6, "ELIXIR On-Cloud · brand kit", T_TITLE, ROYAL, 700),
         text(W - M, M + 6, f"{STATUS} · page {page} of 2", 10.5, MUTED, 400, "end")]
    # Watermark, bottom right: (c) 2026 + ELIXIR On-Cloud lockup
    s, lw, _ = logo("eoc/logo_elixir_on_cloud_lockup.svg", W - M, H - 15, h=8, anchor="end")
    b.append(s)
    b.append(text(W - M - lw - 3, H - 9.6, "© 2026", T_SMALL, MUTED, 400, "end"))
    return "".join(b)


def centred_logo(rel: str, x: float, y: float, w: float, h: float, lh: float) -> str:
    """Logo of drawn height `lh`, centred in the box (x, y, w, h)."""
    r = logo_ratio(rel)
    return logo(rel, x + (w - lh * r) / 2, y + (h - lh) / 2, h=lh)[0]


# --- Page 1 -------------------------------------------------------------------
TYPE_EXTRA = [
    ("lato", "Lato · web", 400, 15, 0.0,
     "Analyses reach data wherever they live",
     "Websites and web apps (landing page, docs, portal). Regular, Bold; Open Sans stays for print and slides."),
    ("merriweather", "Merriweather · secondary", 400, 14, 0.0,
     "Data owners stay in control.",
     "Rarely, to make a point: a quote or a pull line. Never body text; one line per page at most."),
    ("mono", "Noto Sans Mono · monospaced", 400, 12, 0.0,
     "GET /ga4gh/tes/v1/tasks",
     "Code, commands, endpoints and identifiers in technical material. Same design family as Open Sans."),
    ("patrickhand", "Patrick Hand · handwritten", 400, 16, 0.0,
     "try it on the testbed!",
     "Persona speech bubbles (flyer, poster); rarely, hand notes on a diagram or a slide."),
]


def page1() -> str:
    b = [header(1)]

    # Colours
    y = 40
    b.append(label(M, y, "Colours"))
    for i, (col, name, hexv, role) in enumerate(SWATCHES):
        x = M + i * 48
        b.append(box(x, y + 4, 44, 22, col, col in (PAPER, TINT)))
        b.append(text(x, y + 33, name, T_NAME, GREY, 600))
        b.append(text(x, y + 38, hexv, T_NAME, MUTED))
        s, _ = para(x, y + 43, role, T_SMALL, 44, MUTED, lead=1.25)
        b.append(s)
    b.append(text(M, y + 57, "ELIXIR Brand Guidelines 2025 palette; teal from the ELIXIR On-Cloud logo. "
                  "The On-Cloud logo keeps its own orange #F17C21.", T_SMALL, MUTED))

    # Type: Open Sans hierarchy (left), extra sets (right)
    y = 112
    b.append(label(M, y, "Type · Open Sans (print, slides)"))
    rows = [(26, 600, ROYAL, "Mission line", "SemiBold · flyer 19 pt · poster 84 pt · slides 32–40 pt"),
            (16, 700, ROYAL, "Section heading", "Bold · flyer 14 pt · poster 60 pt · slides 32 pt"),
            (10.5, 400, GREY, "Body and labels", "Regular, SemiBold · flyer from 7 pt · poster from 24 pt · slides from 20 pt"),
            (8, 400, MUTED, "Captions, funding line", "Regular · flyer from 6 pt · poster from 20 pt")]
    yy = y + 14
    for size, wt, col, sample, spec in rows:
        b.append(text(M, yy, sample, size, col, wt))
        s, _ = para(M + 92, yy, spec, T_SMALL, 92, MUTED, lead=1.25)
        b.append(s)
        yy += max(size * PT * 1.1, 7) + 7

    x0 = 222
    b.append(label(x0, y, "Type · further sets (all on Google Fonts, open licence)"))
    yy = y + 10
    for fam, name, wt, size, skew, sample, use in TYPE_EXTRA:
        b.append(text(x0, yy + 3, name, T_NAME, GREY, 600))
        s, _ = path_text(x0, yy + 12, sample, size, fam, ROYAL, wt, skew=skew)
        b.append(s)
        s, _ = para(x0 + 82, yy + 3, use, T_SMALL, W - M - x0 - 82, MUTED, lead=1.3)
        b.append(s)
        yy += 19

    # Icons, all grey
    y = 206
    b.append(label(M, y, "Icons · 24-unit grid · round caps · one colour"))
    names = ["open", "standards", "cloudnative", "vendor", "tasks", "workflows", "find", "data",
             "discover", "access", "identity", "permission", "chain", "operators", "developers",
             "researchers", "agent", "docs", "node"]
    step = (W - 2 * M - 11) / (len(names) - 1)
    for i, n in enumerate(names):
        x = M + i * step
        b.append(icon(n, x, y + 6, 11, ICON_GREY, 1.8))
        b.append(text(x + 5.5, y + 23.5, n, T_SMALL - 0.5, MUTED, 400, "middle"))
    b.append(text(M, y + 31, "Grey by default; a category colour only where the colour carries meaning "
                  "(Compute teal, tools and data orange, Trust royal blue). "
                  "Files: SVG and PNG (32–1024 px high) in all eight colours.", T_SMALL, MUTED))

    # Network pattern
    y = 247
    b.append(label(M, y, "Network pattern · dark areas only"))
    b.append(box(M, y + 4, 300, 30, ROYAL))
    b.append(network(M, y + 4, 300, 30, 46, seed=9, link=26, dot=0.7, opacity=0.6))
    return doc(W, H, "".join(b), "#FFFFFF")


# --- Page 2 -------------------------------------------------------------------
LOGOS = [
    # (file, kind, background, caption)
    ("eoc/logo_elixir_on_cloud_lockup.svg", "lockup", PAPER, "Lockup · day"),
    ("eoc/logo_elixir_on_cloud_lockup_night.svg", "lockup", ROYAL, "Lockup · night"),
    ("eoc/logo_elixir_on_cloud.svg", "wordmark", PAPER, "Wordmark · day"),
    ("eoc/logo_elixir_on_cloud_night.svg", "wordmark", ROYAL, "Wordmark · night"),
    ("eoc/logo_elixir_on_cloud_mono.svg", "wordmark", ROYAL, "Wordmark · mono"),
    ("eoc/logo_elixir_on_cloud_mark.svg", "mark", PAPER, "Logomark · day"),
    ("eoc/logo_elixir_on_cloud_mark_night.svg", "mark", ROYAL, "Logomark · night"),
]

USAGE = [
    ("Lockup", "the default: flyers, posters, title slides, site headers. Minimum 40 mm or 300 px wide."),
    ("Wordmark", "where ELIXIR is already present (ELIXIR templates, next to the ELIXIR logo and "
                 "funding line) or space is wide and low. Minimum 25 mm or 150 px."),
    ("Mono", "on photos or colours where the colour versions fail, and one-colour print."),
    ("Logomark", "favicons, app icons, avatars, small spaces; only where the full name is nearby. "
                 "Minimum 6 mm or 16 px."),
    ("Day, night", "day on paper and light areas; night on royal blue and dark areas."),
    ("Never", "recolour, stretch, outline, add effects or rebuild; place on busy images; put "
              "Node logos next to the main ELIXIR logo."),
]

# Integrations example: no commercial logos, no outdated variants, no captions.
MATRIX = [
    ["tech/nextflow-logo-bg-light.svg", "tech/snakemake.svg", "tech/openwdl-full-cyan-logo-black-text.svg"],
    ["tech/kubernetes.svg", "tech/openid.svg"],
]


def equal_area(ratio: float, unit: float) -> tuple[float, float]:
    """Width and height of a logo with the area of a `unit` x `unit` square."""
    h = unit / ratio ** 0.5
    return h * ratio, h


def clear_frame(x: float, y: float, w: float, h: float, c: float, col: str = ORANGE) -> str:
    """Dashed clear-space frame around a drawn box."""
    return (f'<rect x="{x - c:.2f}" y="{y - c:.2f}" width="{w + 2 * c:.2f}" height="{h + 2 * c:.2f}" '
            f'fill="none" stroke="{col}" stroke-width="0.3" stroke-dasharray="1.2 0.8"/>')


def page2() -> str:
    b = [header(2)]

    # Logo variants; each box leaves at least the clear space around its logo.
    y = 40
    b.append(label(M, y, "Logos"))
    cells = [  # (index, x, y, w, h, drawn height)
        (0, M, y + 4, 112, 40, 22), (1, M + 118, y + 4, 112, 40, 22),
        (2, M, y + 53, 72, 28, 8.5), (3, M + 79, y + 53, 72, 28, 8.5), (4, M + 158, y + 53, 72, 28, 8.5),
        (5, M, y + 90, 44, 34, 11), (6, M + 50, y + 90, 44, 34, 11),
    ]
    for i, x, cy, w, h, lh in cells:
        rel, kind, bg, cap = LOGOS[i]
        r = logo_ratio(rel)
        c = CLEAR[kind] * lh
        assert lh * r + 2 * c <= w + 0.01 and lh + 2 * c <= h + 0.01, (rel, w, h)
        b.append(box(x, cy, w, h, bg))
        b.append(centred_logo(rel, x, cy, w, h, lh))
        b.append(text(x, cy + h + 4.2, cap, T_SMALL, MUTED))

    # Files note next to the logomarks
    fx = M + 102
    s, _ = para(fx, y + 96, "Files for every variant: SVG, PNG 32–2048 px high and, for the logomark, "
                "ICO; each with and without clear space.", T_SMALL, 128, MUTED, lead=1.3)
    b.append(s)

    # Clear space (right column)
    x0 = 262
    b.append(label(x0, y, "Clear space x"))
    # lockup with "el"
    lh = 13
    rel = "eoc/logo_elixir_on_cloud_lockup.svg"
    lw = lh * logo_ratio(rel)
    c = CLEAR["lockup"] * lh
    lx, ly = x0 + c + 2, y + 8 + c
    b.append(clear_frame(lx, ly, lw, lh, c))
    b.append(logo(rel, lx, ly, h=lh)[0])
    s, _ = para(lx + lw + c + 6, ly + 3, "Lockup: x = the width of “el” (the ELIXIR rule).",
                T_SMALL, W - M - (lx + lw + c + 6), GREY, lead=1.3)
    b.append(s)
    # wordmark with the power O
    lh = 6
    rel = "eoc/logo_elixir_on_cloud.svg"
    lw = lh * logo_ratio(rel)
    c = CLEAR["wordmark"] * lh
    lx, ly = x0 + c + 2, y + 44 + c
    b.append(clear_frame(lx, ly, lw, lh, c))
    b.append(logo(rel, lx, ly, h=lh)[0])
    s, _ = para(lx + lw + c + 6, ly + 1, "Wordmark and logomark: x = the width of the power “O”.",
                T_SMALL, W - M - (lx + lw + c + 6), GREY, lead=1.3)
    b.append(s)

    # Usage
    yy = y + 76
    b.append(label(x0, yy, "When to use what"))
    yy += 6
    for head, body in USAGE:
        b.append(text(x0, yy, head, T_SMALL, GREY, 700))
        s, end = para(x0 + 19, yy, body, T_SMALL, W - M - x0 - 19, GREY, lead=1.3)
        b.append(s)
        yy = end + 4.6

    # Integrations
    y = 186
    b.append(label(M, y, "Integrations · light areas only"))
    rules = [
        "Only official, current logos; no captions or combinations of our own.",
        "Clear space around each logo: one third of its height (the “el” proportion); "
        "clear spaces may touch, never overlap.",
        "Mixed shapes: give each logo the same area, not the same height; "
        "no logo taller than its cell allows.",
        "Several rows: equal cells, logos centred in both directions, columns aligned; "
        "an incomplete last row is centred.",
    ]
    yy = y + 7
    for i, r in enumerate(rules):
        b.append(text(M, yy, f"{i + 1}", T_SMALL, ORANGE, 700))
        s, end = para(M + 4, yy, r, T_SMALL, 118, GREY, lead=1.3)
        b.append(s)
        yy = end + 4.4

    # Equal-area diagram: wide, square, tall
    dy = yy + 2
    unit = 9
    dx = M + 4
    for ratio, name in ((4.0, "wide"), (1.0, "square"), (0.5, "high")):
        w, h = equal_area(ratio, unit)
        top = dy + (unit * 1.42 - h) / 2
        b.append(f'<rect x="{dx:.2f}" y="{top:.2f}" width="{w:.2f}" height="{h:.2f}" rx="0.6" fill="{TINT}" '
                 f'stroke="{MUTED}" stroke-width="0.3"/>')
        b.append(clear_frame(dx, top, w, h, h / 3))
        b.append(text(dx + w / 2, dy + unit * 1.42 + 7.5, name, T_SMALL - 0.5, MUTED, 400, "middle"))
        dx += w + h / 3 + 10

    # Example: two rows, equal cells
    ex, ey, ew, eh = 150, y + 4, 180, 74
    b.append(box(ex, ey, ew, eh, PAPER))
    ncol = max(len(r) for r in MATRIX)
    pad = 8
    cw = (ew - 2 * pad) / ncol
    ch = (eh - 2 * pad) / len(MATRIX)
    unit = 13.5  # square logos: height `unit`
    for ri, row in enumerate(MATRIX):
        off = (ncol - len(row)) * cw / 2
        for ci, rel in enumerate(row):
            r = logo_ratio(rel)
            w, h = equal_area(r, unit)
            k = min(1.0, (cw - 2 * h / 3) / w, (ch - 2 * h / 3) / h)
            w, h = w * k, h * k
            cx = ex + pad + off + ci * cw + cw / 2
            cy = ey + pad + ri * ch + ch / 2
            b.append(logo(rel, cx - w / 2, cy - h / 2, w=w)[0])
    b.append(text(ex, ey + eh + 4.2, "Example: Nextflow · Snakemake · WDL · Kubernetes · OpenID Connect (last row centred)",
                  T_SMALL, MUTED))
    return doc(W, H, "".join(b), "#FFFFFF")


if __name__ == "__main__":
    out = Path(__file__).resolve().parents[1] / "out"
    out.mkdir(exist_ok=True)
    (out / "brand-kit-p1.svg").write_text(page1(), encoding="utf-8")
    (out / "brand-kit-p2.svg").write_text(page2(), encoding="utf-8")
    print("ok")
