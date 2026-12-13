"""A5 flyer (two-sided) for ELIXIR On-Cloud, round 5. Texts: ../wording.md.

Front: identity, mission, vision, commitments, the three pillars, call to action, footer.
Back: page header, Toolkit, Trust and Testbed in equal royal-blue containers, the same footer.
Persona bubbles in Patrick Hand (round 5).
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from kit import *  # noqa: F403
import kit

# Icons shared with the GA4GH figure (build/ga4gh_schema.py).
kit.ICONS.setdefault("person", '<circle cx="12" cy="8" r="3.5"/><path d="M5 20a7 7 0 0 1 14 0"/>')
kit.ICONS.setdefault("gateway", '<path d="M3 12h7M10 12l4-6h7M10 12l4 6h7M10 12h11"/>')
kit.ICONS.setdefault("tool", '<path d="M14.7 6.3a4 4 0 0 0-5.4 5.2L4 16.8V20h3.2l5.3-5.3a4 4 0 0 0 '
                     '5.2-5.4l-2.6 2.6-2.4-.6-.6-2.4z"/>')
kit.ICONS.setdefault("integrators", kit.ICONS["developers"])
kit.ICONS.setdefault("clients", '<rect x="4" y="5" width="16" height="11" rx="1.5"/><path d="M2 19h20"/>')
kit.ICONS.setdefault("plugins", '<path d="M10 4a2 2 0 0 1 4 0v2h4v4h2a2 2 0 0 1 0 4h-2v4h-4v-2a2 2 0 0 0-4 0v2H6v-4'
                     'h2a2 2 0 0 0 0-4H6V6h4z"/>')
kit.ICONS.setdefault("utilities", '<path d="M4 7h10M18 7h2M4 17h4M12 17h8"/><circle cx="16" cy="7" r="2"/>'
                     '<circle cx="10" cy="17" r="2"/>')

B = 3.0                 # bleed
W, H = 148 + 2 * B, 210 + 2 * B
M = B + 11              # trim + margin
CW = W - 2 * M          # content width
WHITE = "#FFFFFF"
ON_DARK = "#CFE8EE"     # secondary text on royal blue

# --- Words (single source: ../wording.md) ---------------------------------------
URLS = {  # short redirects (docs#277)
    "operators": "https://docs.elixir-on.cloud/operators",
    "integrators": "https://docs.elixir-on.cloud/integrators",
    "researchers": "https://docs.elixir-on.cloud/researchers",
}
PERSONAS = [
    ("operators", "Operators", "We want our own federation.", "Deploy"),
    ("integrators", "Integrators", "My service should plug in.", "Integrate"),
    ("researchers", "Researchers", "I want to run my analysis.", "Run"),
]
COMMITMENTS = [  # left column, right column, row by row
    ("open", "Open-source", "permissive · no copyleft"),
    ("standards", "Standards-based", "GA4GH · OIDC/OAuth"),
    ("vendor", "Vendor-agnostic", "any cloud · any implementation"),
    ("agent", "Agent-ready", "open specs · discoverable services"),
]
VISION = ["Analyses travel to the data, wherever it lives –", "and its owners stay in control."]
# The three pillars, in this order everywhere: title, title line (back), short line (front).
PILLARS = [
    ("Toolkit", "Open building blocks for federated analysis", "open building blocks"),
    ("Trust", "Proven industry standards: OIDC/OAuth", "proven industry standards"),
    ("Testbed", "A live federation to try them on", "live federation"),
]
CORE = [  # Toolkit core services (category, icon, capability, interface)
    ("compute", "workflows", "Run workflows", "WES"),
    ("compute", "tasks", "Run tasks", "TES"),
    ("assets", "tool", "Access tools", "TRS"),
    ("assets", "discover", "Access services", "Service Registry"),
]
AUXILIARY = [("clients", "Clients"), ("plugins", "Plugins"), ("utilities", "Utilities")]
COLOUR = {"compute": TEAL, "assets": ORANGE}
LEGEND = [("compute", "Compute"), ("assets", "Assets")]
PLUG_IN = "Any standards-compliant implementation plugs in: ours, partners’, yours."
TRUST_STEPS = [
    ("identity", "Who you are", "one login, every service"),
    ("permission", "What you may do", "restrictive policies · no sharing"),
    ("chain", "Every hop", "can only narrow"),
]
TESTBED_LINE = "Nodes across Europe · academic and commercial clouds · one federation"
CHAIN = [  # icon or None (nodes), label, colour on royal blue
    ("person", "Portal", WHITE),
    ("workflows", "Orchestrators", WHITE),
    ("gateway", "Task gateway", WHITE),
    (None, "Nodes", WHITE),
]
HOPS = ["WES", "TES", "TES"]  # interface on each arrow
GROUPS = {1: ["nextflow", "snakemake", "wdl", "nvflare"], 3: ["kubernetes", "openshift", "nebius"]}
# Funding acknowledgement: the agreed wording (round 8), only "organization" -> "organisation" (UK).
# The DOI line is gone (round 8). Wrapped to the space beside the logos by wrap_words().
FUNDING = ("ELIXIR On-Cloud is funded by ELIXIR, the research infrastructure for life-science data. "
           "Further contributions came through ELIXIR-STEERS, funded by the European Union under grant "
           "agreement No 101131096, and Google Summer of Code, via the GA4GH organisation.")
EU_EMBLEM = "eu/EU-emblem_RGB.svg"  # official EU emblem (european-union.europa.eu), white border included
ELIXIR_CLEAR = 0.343  # ELIXIR logo clear space ("el" width) as a fraction of its height (brand kit)
WEBSITE, EMAIL = "elixir-on.cloud", "cloud-service@elixir-europe.org"


def cap(size: float) -> float:
    """Cap height of Open Sans at `size` pt, in mm."""
    return 0.714 * size * PT


# --- Persona quotes in three typefaces --------------------------------------------
# None = Open Sans italic; "serif" = Merriweather; "hand" = Caveat. family, size factor, skew, weight.
QUOTE_STYLES = {"caveat": ("caveat", 1.4, 0.0, 600), "patrickhand": ("patrickhand", 1.15, 0.0, 400),
                "gochihand": ("gochihand", 1.3, 0.0, 400)}


def quote_width(s: str, size: float, style: str | None) -> float:
    if style is None:
        return text_width(s, size, 400, italic=True)
    fam, k, sk, wt = QUOTE_STYLES[style]
    return path_text(0, 0, s, size * k, fam, weight=wt, skew=sk)[1]


def quote_wrap(s: str, size: float, max_mm: float, style: str | None) -> list[str]:
    lines: list[str] = []
    cur = ""
    for word in s.split():
        cand = f"{cur} {word}".strip()
        if quote_width(cand, size, style) <= max_mm or not cur:
            cur = cand
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def quote_line(x: float, y: float, s: str, size: float, fill: str, style: str | None,
               anchor: str = "start") -> str:
    if style is None:
        return text(x, y, s, size, fill, 400, anchor, italic=True)
    fam, k, sk, wt = QUOTE_STYLES[style]
    return path_text(x, y, s, size * k, fam, fill, weight=wt, anchor=anchor, skew=sk)[0]


def bubble(x: float, y: float, w: float, h: float, fill: str, side: int, tail: float,
           r: float | None = None) -> str:
    """Speech bubble with a pointer under its centre: side -1 points south-east from left of
    centre, 0 straight down, +1 south-west from right of centre. `tail` = pointer length."""
    r = r if r is not None else min(2.2, h / 2)
    cx = x + w / 2
    half = tail * 0.45
    if side == 0:
        b0, b1, tip = cx - half, cx + half, cx
    elif side < 0:
        b0, b1, tip = cx - 3 * half, cx - half, cx - 0.2 * half
    else:
        b0, b1, tip = cx + half, cx + 3 * half, cx + 0.2 * half
    yb = y + h
    return (f'<path d="M{x + r:.3f} {y:.3f}H{x + w - r:.3f}A{r} {r} 0 0 1 {x + w:.3f} {y + r:.3f}'
            f'V{yb - r:.3f}A{r} {r} 0 0 1 {x + w - r:.3f} {yb:.3f}H{b1:.3f}L{tip:.3f} {yb + tail:.3f}'
            f'L{b0:.3f} {yb:.3f}H{x + r:.3f}A{r} {r} 0 0 1 {x:.3f} {yb - r:.3f}V{y + r:.3f}'
            f'A{r} {r} 0 0 1 {x + r:.3f} {y:.3f}Z" fill="{fill}"/>')


# --- Shared parts --------------------------------------------------------------------
CONTACT = f"{WEBSITE}  ·  {EMAIL}"  # two spaces each side of the middle dot
CONTACT_BASE = H - M  # baseline of the contact line, same on both pages


def wrap_words(s: str, size: float, width: float, weight: int = 400,
               keep: tuple[str, ...] = ("No 101131096",)) -> list[str]:
    """Greedy word wrap at `size` pt into lines no wider than `width` mm; phrases in `keep` never
    break."""
    for k in keep:
        s = s.replace(k, k.replace(" ", "\u00a0"))
    lines: list[str] = []
    for word in s.split(" "):
        trial = f"{lines[-1]} {word}" if lines else word
        if lines and text_width(trial.replace("\u00a0", " "), size, weight) <= width:
            lines[-1] = trial
        else:
            lines.append(word)
    return [ln.replace("\u00a0", " ") for ln in lines]


def funding_block(x: float, top: float, logo_h: float, size: float, fill: str, right: float,
                  gap: float, elixir: str) -> str:
    """ELIXIR logo, then the EU emblem at the same height after the ELIXIR clear space, then the
    funding sentence wrapped to `right` and centred on the logos (round 8)."""
    out = []
    s, lw, _ = logo(elixir, x, top, h=logo_h)
    out.append(s)
    ex = x + lw + ELIXIR_CLEAR * logo_h
    s, ew, _ = logo(EU_EMBLEM, ex, top, h=logo_h)
    out.append(s)
    tx = ex + ew + gap
    lines = wrap_words(FUNDING, size, right - tx)
    # start each sentence on a new line when that costs no extra line
    head, rest = FUNDING.split(". ", 1)
    by_sentence = wrap_words(head + ".", size, right - tx) + wrap_words(rest, size, right - tx)
    if len(by_sentence) <= len(lines):
        lines = by_sentence
    lead = size * PT * 1.4
    b1 = top + logo_h / 2 + cap(size) / 2 - (len(lines) - 1) * lead / 2
    for i, line in enumerate(lines):
        out.append(text(tx, b1 + i * lead, line, size, fill))
    return "".join(out)


def footer(funding: bool, logo_h: float = 8.5, size: float = 6.0, contact: float = 7.2,
           gap: float = 4.0, row_gap: float = 4.0) -> str:
    """Left-aligned footer. Every page: the contact line on the bottom margin. Back only: the
    ELIXIR logo and the EU emblem with the funding sentence beside them, above the contact line."""
    out = []
    if funding:
        top = CONTACT_BASE - cap(contact) - row_gap - logo_h
        out.append(funding_block(M, top, logo_h, size, MUTED, W - M, gap, "elixir/ELIXIR_logo_standard.svg"))
    out.append(text(M, CONTACT_BASE, CONTACT, contact, ROYAL, 600, preserve=True))
    return "".join(out)


FOOTER_TOP = CONTACT_BASE - cap(7.2) - 4.0 - 8.5  # top of the back's funding block


def royal_card(x: float, y: float, w: float, h: float, r: float = 3.0) -> str:
    return f'<rect x="{x:.2f}" y="{y:.2f}" width="{w:.2f}" height="{h:.2f}" rx="{r}" fill="{ROYAL}"/>'


def chip(cx: float, cy: float, s: float) -> str:
    """White rounded square behind a logomark: partner logos sit on light areas only."""
    return (f'<rect x="{cx - s / 2:.3f}" y="{cy - s / 2:.3f}" width="{s:.3f}" height="{s:.3f}" '
            f'rx="{s * 0.22:.3f}" fill="#FFFFFF"/>')


def nodes_icon(cx: float, cy: float, t: float, col: str, sw: float) -> str:
    """Nodes: three small hollow service tiles in a triangle, connected by lines."""
    sz = t * 0.36
    pts = [(cx, cy - t * 0.3), (cx - t * 0.34, cy + t * 0.28), (cx + t * 0.34, cy + t * 0.28)]
    out = [f'<path d="M{pts[0][0]:.3f} {pts[0][1]:.3f}L{pts[1][0]:.3f} {pts[1][1]:.3f}'
           f'L{pts[2][0]:.3f} {pts[2][1]:.3f}Z" fill="none" stroke="{col}" stroke-width="{sw:.3f}"/>']
    for x, y in pts:
        out.append(f'<rect x="{x - sz / 2:.3f}" y="{y - sz / 2:.3f}" width="{sz:.3f}" height="{sz:.3f}" '
                   f'rx="{sz * 0.22:.3f}" fill="{ROYAL}" stroke="{col}" stroke-width="{sw:.3f}"/>')
    return "".join(out)


def wedge(x: float, cy: float, w: float, hl: float, hr: float, gid: str,
          c0: str = TINT, c1: str = TINT) -> str:
    """The Trust band of the GA4GH figure, narrowing from left to right (light on royal blue)."""
    return (f'<defs><linearGradient id="{gid}" x1="0" x2="1" y1="0" y2="0">'
            f'<stop offset="0" stop-color="{c0}"/><stop offset="1" stop-color="{c1}"/>'
            f'</linearGradient></defs>'
            f'<path d="M{x:.2f} {cy - hl:.2f}L{x + w:.2f} {cy - hr:.2f}L{x + w:.2f} {cy + hr:.2f}'
            f'L{x:.2f} {cy + hl:.2f}Z" fill="url(#{gid})"/>')


def arrow_h(x1: float, x2: float, y: float, col: str = TEAL, sw: float = 0.5, hd: float = 1.3) -> str:
    return (f'<path d="M{x1:.2f} {y:.2f}H{x2:.2f}m{-hd}-{hd} {hd} {hd} {-hd} {hd}" stroke="{col}" '
            f'stroke-width="{sw}" fill="none" stroke-linecap="round" stroke-linejoin="round"/>')


def ga4gh_button(x_right: float, cy: float, h: float) -> str:
    """Full GA4GH logo on a white rounded button, right-aligned, like the LS Login button."""
    pad = h * 0.18
    lh = h - 2 * pad
    lw = lh * logo_ratio("partners/ga4gh.svg")
    w = lw + 2 * pad * 1.6
    x = x_right - w
    return (f'<rect x="{x:.3f}" y="{cy - h / 2:.3f}" width="{w:.3f}" height="{h:.3f}" rx="{h * 0.2:.3f}" '
            f'fill="#FFFFFF"/>' + logo("partners/ga4gh.svg", x + pad * 1.6, cy - lh / 2, h=lh)[0])


def ls_login_button(x: float, y: float, h: float) -> tuple[str, float]:
    """Official LS Login button (PNG from lifescience-ri.eu/ls-login, 450 x 100 px)."""
    w = h * 4.5
    return png("ls-login-button-grey-wide.png", x, y, w, h), w


# --- Front ------------------------------------------------------------------------------
def front(style: str = "patrickhand") -> str:
    b = []
    b.append(f'<defs><linearGradient id="fg" x1="0" y1="0" x2="0.4" y2="1">'
             f'<stop offset="0" stop-color="{ROYAL}"/><stop offset="1" stop-color="{ROYAL_DEEP}"/>'
             f'</linearGradient></defs>')
    body = []  # dark-band content; the band height follows it

    # identity
    b0 = b
    b = body
    s, lw, lh = logo("eoc/logo_elixir_on_cloud_lockup_night.svg", M, M, w=66)
    b.append(s)
    y = M + lh + 6.5
    b.append(text(M, y, "A service of the ELIXIR Compute Platform · GA4GH Driver Project",
                  6.8, ON_DARK_MUTED, 400))

    # mission and vision
    y += 13.0
    s, y = para(M, y, "Blueprints for standards-based compute federation in the life sciences.",
                19, CW - 6, WHITE, 600, lead=1.2)
    b.append(s)
    y += 10.0
    for i, line in enumerate(VISION):
        b.append(text(M, y + i * 10.5 * PT * 1.35, line, 10.5, ON_DARK, 400))
    y += 10.5 * PT * 1.35

    # commitments: 2 columns x 2 rows; icons left, text left-aligned
    gy = y + 9.0
    ic = 8.5
    for i, (icn, title, qual) in enumerate(COMMITMENTS):
        cy = gy + (i // 2) * 14.0
        x = M + (i % 2) * CW / 2
        b.append(icon(icn, x, cy - 1, ic, ORANGE, 1.9))
        b.append(text(x + 11.5, cy + 3.2, title, 9.5, WHITE, 600))
        b.append(text(x + 11.5, cy + 7.6, qual, 6.8, ON_DARK_MUTED, 400))
    y = gy + 14.0 + 7.6

    # three pillars: three left-aligned columns
    ly = y + 7.0
    b.append(f'<path d="M{M} {ly}H{M + CW}" stroke="#FFFFFF" stroke-opacity="0.18" stroke-width="0.25"/>')
    ny = ly + 4.5 + cap(9.5)
    for i, (name, _, desc) in enumerate(PILLARS):
        x = M + i * CW / 3
        b.append(text(x, ny, name, 9.5, TEAL, 700))
        b.append(text(x, ny + 4.2, desc, 6.2, ON_DARK_MUTED, 400))
    split = ny + 4.2 + 6.5  # dark above, paper below
    b = b0
    b.append(f'<rect width="{W}" height="{split:.2f}" fill="url(#fg)"/>')
    b.append(network(M + 74, 0, W - M - 74, 32, 22, seed=11, link=22, dot=0.55, opacity=0.55))
    b.extend(body)

    # call to action on paper
    size = 7.4  # shrink only if a variant's widest quote would not leave 4 mm between bubbles
    while max(quote_width(q, size, style) for _, _, q, _ in PERSONAS) + 7.0 > (CW - 8) / 3:
        size -= 0.1
    bw = max(quote_width(q, size, style) for _, _, q, _ in PERSONAS) + 7.0
    bh = 7.2
    by = split + 8.0
    tail = 2.6
    xs = [M, W / 2 - bw / 2, M + CW - bw]
    for i, ((key, _, quote, verb), bx) in enumerate(zip(PERSONAS, xs)):
        cx = bx + bw / 2
        b.append(bubble(bx, by, bw, bh, TINT, i - 1, tail))
        base = by + bh / 2 + cap(size) / 2 + 0.25
        b.append(quote_line(cx, base, quote, size, ROYAL, style, "middle"))
        iy = by + bh + tail + 2.0
        b.append(icon(key, cx - 3.1, iy, 6.2, TEAL, 2.0))
        vy = iy + 6.2 + 2.2 + cap(8.5)
        b.append(text(cx, vy, verb, 8.5, ORANGE, 700, "middle"))
        q = 16.0
        b.append(qr(URLS[key], cx - q / 2, vy + 2.8, q, ROYAL))

    b.append(footer(False))
    return doc(W, H, "".join(b))


# --- Back -------------------------------------------------------------------------------
P = 5.0       # padding inside containers, all four sides
TOOLKIT_GAP = 9.46     # mm: reference gap, "Run workflows" ink end to "Run tasks" icon ink (render)
TEXT_INK_R = -0.07     # text_width end minus ink end of "Access services" (ink end 84.96 mm on the render)
CHIP = 7.4             # logomark chip (Testbed integrations, GA4GH in Toolkit)
CLIENTS_INK_L = 0.01   # "clients" icon box to its ink (measured on the render)
CONTENT_TOP = 13.7     # first content (cap top or tile top) below the container top
CONTENT_BOTTOM = 41.0  # last content ink above the bottom line (Toolkit rows, Testbed chips)
GAP = 4.0     # between containers
PAD_X = 5.0   # containers reach PAD_X beyond the text margin


def title_row(x: float, top: float, title: str, line: str) -> str:
    base = top + P + cap(14)
    return (text(x, base, title, 14, WHITE, 700)
            + text(x + text_width(title, 14, 700) + 3, base, line, 7.8, ON_DARK, 400))


def label(x: float, y: float, s: str) -> str:
    return text(x, y, s.upper(), 6.0, ON_DARK_MUTED, 700, spacing=0.35)


def back() -> str:
    b = []
    # page header: On-Cloud lockup (small) + "Products"
    s, lw, lh = logo("eoc/logo_elixir_on_cloud_lockup.svg", M, M - 1, w=40)
    b.append(s)
    b.append(text(M + lw + 6, M - 1 + lh / 2 + cap(14) / 2, "Products", 14, ROYAL, 700))
    hy = M - 1 + lh + 5.0

    cx0, cw = M - PAD_X, CW + 2 * PAD_X
    bottom = FOOTER_TOP - 6.5
    h_big = 54.0
    h_trust = bottom - hy - 2 * GAP - 2 * h_big

    # --- Toolkit ---------------------------------------------------------------
    t = hy
    b.append(royal_card(cx0, t, cw, h_big))
    b.append(title_row(M, t, *PILLARS[0][:2]))
    ly = t + CONTENT_TOP + cap(6.0)
    b.append(label(M, ly, "Core services"))
    # Measured on the round-4 render (200 dpi): 74 px = 9.40 mm from the ink end of "Run workflows"
    # to the ink start of the "Run tasks" icon. Applied (a) from the ink end of "Access services" to
    # the separator and (b) from the separator to the ink start of the "Clients" icon.
    access_end = M + 39.5 + 10.5 + text_width("Access services", 8.2, 600) - TEXT_INK_R
    split_x = access_end + TOOLKIT_GAP
    ax = split_x + TOOLKIT_GAP - CLIENTS_INK_L
    b.append(label(ax + CLIENTS_INK_L, ly, "Auxiliary tooling"))
    tw = 39.5
    for i, (cat, icn, capn, iface) in enumerate(CORE):
        x = M + (i % 2) * tw
        y = t + 18.0 + (i // 2) * 15.0
        col = COLOUR[cat]
        b.append(icon(icn, x, y, 8, col, 1.9))
        b.append(text(x + 10.5, y + 3.6, capn, 8.2, WHITE, 600))
        b.append(text(x + 10.5, y + 7.6, iface, 6.8, col, 700))
    lgy = t + CONTENT_BOTTOM  # bottom of the last core row
    b.append(f'<path d="M{split_x:.2f} {ly - cap(6.0):.2f}V{lgy:.2f}" stroke="{ON_DARK_MUTED}" '
             f'stroke-width="0.3"/>')
    for i, (icn, item) in enumerate(AUXILIARY):
        ay = t + 18.0 + i * 8.5
        b.append(icon(icn, ax, ay + 0.6, 5.6, ON_DARK, 1.9))
        b.append(text(ax + 8.0, ay + 4.8, item, 8.2, ON_DARK, 600))
    b.append(text(M, t + h_big - P - 0.6, PLUG_IN, 7.8, WHITE, 600, italic=True))
    # GA4GH logomark in the Testbed chip box, bottom right on the plug-in row, flush with the padding
    gch = CHIP
    gx, gy = M + CW - gch / 2, t + h_big - P - gch / 2
    b.append(chip(gx, gy, gch))
    b.append(logomark("ga4gh", gx, gy, gch * 0.72))
    # round 6: OpenID Foundation logomark above it, same box, gap = the Testbed chip gap (1.5 mm)
    oy = gy - gch - 1.5
    b.append(chip(gx, oy, gch))
    mh_ = gch * 0.72
    mw_ = mh_ * 350 / 324  # official raster mark, 350 x 324 px
    if mw_ > gch * 0.72:
        mw_, mh_ = gch * 0.72, gch * 0.72 * 324 / 350
    b.append(png("openid-foundation-mark.png", gx - mw_ / 2, oy - mh_ / 2, mw_, mh_))

    # --- Trust -----------------------------------------------------------------
    t = hy + h_big + GAP
    b.append(royal_card(cx0, t, cw, h_trust))
    b.append(title_row(M, t, *PILLARS[1][:2]))
    band_top = t + CONTENT_TOP
    band_bot = t + h_trust - P
    hl = (band_bot - band_top) / 2
    cy = band_top + hl
    b.append(wedge(M, cy, CW, hl, hl * 0.5, "trustf"))
    xs = [M + 3.5, M + 46.0, M + 92.0]
    for (icn, hd, det), x in zip(TRUST_STEPS, xs):
        b.append(icon(icn, x, cy - 3.4, 6.8, ROYAL, 1.9))
        b.append(text(x + 8.6, cy - 0.6, hd, 7.4, ROYAL, 700))
        b.append(text(x + 8.6, cy + 2.9, det, 6.0, GREY, 400))

    # --- Testbed ---------------------------------------------------------------
    t = hy + h_big + GAP + h_trust + GAP
    b.append(royal_card(cx0, t, cw, h_big))
    b.append(title_row(M, t, *PILLARS[2][:2]))
    inset = 0.0  # round 6: stops spread out again; arrows longer by the same amount
    nw = (CW - 2 * inset) / 4
    tile = 11.5
    cut0 = 0.1 * ((CW - 12.0) / 4 - tile - 4.0)  # round-5 trim at each arrow end, kept in mm
    cyc = t + CONTENT_TOP + tile / 2
    centres = [M + inset + nw * (i + 0.5) for i in range(4)]
    for i, ((icn, lab, col), cx) in enumerate(zip(CHAIN, centres)):
        if icn is None:
            b.append(nodes_icon(cx, cyc, tile, col, 0.4))
        else:
            b.append(icon(icn, cx - tile * 0.4, cyc - tile * 0.4, tile * 0.8, col, 1.6))
        b.append(text(cx, cyc + tile / 2 + 1.6 + cap(7.2), lab, 7.2, WHITE, 600, "middle"))
        if i < 3:
            x1, x2 = cx + tile / 2 + 2.0, centres[i + 1] - tile / 2 - 2.0
            cut = cut0  # the gap between arrow ends and stop icons stays as in round 5
            b.append(arrow_h(x1 + cut, x2 - cut, cyc))
            b.append(text((x1 + x2) / 2, cyc - 1.6, HOPS[i], 6.2, TEAL, 700, "middle"))
    ch, cg = CHIP, 1.5
    # last content ends where the Toolkit's does, so the gap before the bottom line is the same
    cyy = t + CONTENT_BOTTOM - ch / 2
    for idx, keys in GROUPS.items():
        n = len(keys)
        x0 = centres[idx] - (n * ch + (n - 1) * cg) / 2 + ch / 2
        for j, k in enumerate(keys):
            x = x0 + j * (ch + cg)
            b.append(chip(x, cyy, ch))
            b.append(logomark(k, x, cyy, ch * 0.72))
    # round 6: LS Login button (moved from Trust, same size) under the Portal stop, centred on the
    # row of integration logomark chips
    bh_ = 4.6
    b.append(ls_login_button(centres[0] - bh_ * 4.5 / 2, cyy - bh_ / 2, bh_)[0])
    b.append(text(M, t + h_big - P - 0.6, TESTBED_LINE, 7.8, WHITE, 600, italic=True))

    b.append(footer(True))
    return doc(W, H, "".join(b))


if __name__ == "__main__":
    out = Path(__file__).resolve().parents[1] / "out"
    out.mkdir(exist_ok=True)
    (out / "flyer-front.svg").write_text(front(), encoding="utf-8")
    (out / "flyer-back.svg").write_text(back(), encoding="utf-8")
    print("ok")
