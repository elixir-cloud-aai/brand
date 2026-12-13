"""A0 portrait poster for ELIXIR On-Cloud. Texts: ../wording.md.

Header band (identity, mission, vision, four commitments in one row); wide royal-blue containers
for Toolkit, Trust and Testbed, one per row as on the flyer back; a fourth row with "Running today"
(map and figures) and "Federation status" (the federation wheel with integration levels); a
spacer line; the call to action (QR codes beside icon and verb); a left-aligned footer. Persona
bubbles in Patrick Hand.
"""

from __future__ import annotations

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import logopaths  # noqa: E402
from kit import *  # noqa: F403
from geo import Map
from flyer import (AUXILIARY, CHAIN, COLOUR, COMMITMENTS, CONTACT, CORE, GROUPS, HOPS,
                   ON_DARK, PERSONAS, PILLARS, PLUG_IN, TESTBED_LINE, TRUST_STEPS, URLS, VISION,
                   cap, chip, funding_block, nodes_icon, quote_line, quote_width, wedge)

W, H = 841.0, 1189.0
M = 48.0
CW = W - 2 * M
GAP = 22.0       # between the two panels of row 4
ROW_GAP = 12.0   # between container rows
P = 20.0         # padding inside every container, all four sides
WHITE = "#FFFFFF"
DESC = 0.24 * 28 * PT  # descender depth of the 28 pt bottom lines
STYLE = "patrickhand"
CHIP = 23.0  # one box for the Testbed logomarks and the GA4GH mark (round 5 fix)
STOP = 26.5  # Testbed stop icons: ink height in mm (the 24-unit icons draw about 0.75 of their box)
AS_OF = "As of 12 December 2026"
AS_OF_PT = 16.0      # round 6: 22 pt minus three steps of the poster's 2-pt ladder
AS_OF_INSET = 8.0    # mm from the right and bottom edges of the panel (padding is 20)

# --- Running today (round 5) -----------------------------------------------------------
SITES = [  # lon, lat, label lines, kind (node | commercial | onboarding)
    (24.66, 60.21, ["ELIXIR Finland"], "node"),
    (16.61, 49.20, ["ELIXIR Czech Republic"], "node"),
    (13.40, 52.52, ["ELIXIR Germany"], "node"),
    (2.36, 48.94, ["JAN DIGITRUST", "on Nebius (France)"], "commercial"),
    (4.90, 52.37, ["ELIXIR Netherlands", "(onboarding)"], "onboarding"),
    (23.73, 37.98, ["ELIXIR Greece", "(onboarding)"], "onboarding"),
]
FIGURES = [("4", "countries"), ("6", "compute nodes"), ("2", "nodes onboarding")]

# --- Federation status: one table, easy to change ------------------------------------------------
# Groups and items ("and" for "&"). Levels: wording.md.
# 0 = no integration, 1 = low or initial, 2 = moderate or partial, 3 = high.
WHEEL_GROUPS = [
    # Identity and access control: 2 (round 8: data access control is not covered yet)
    ("Federated trust", [("Identity and access control", 2), ("Security and privacy", 2),
                         ("Provenance and attestation", 1)]),
    ("Federated discovery", [("Compute discovery", 2), ("Data discovery", 0), ("Tool discovery", 1)]),
    ("Federated orchestration", [("Compute orchestration", 3), ("Data orchestration", 1),
                                 ("Tool orchestration", 1)]),
    ("Federated governance", [("Compliance and auditing", 1), ("Accounting", 1), ("Payments", 0)]),
]
LEVEL_FILL = ["#FFFFFF", "#BFE6EC", "#6CC6D4", "#167F92"]  # white, light, medium, darkest teal
LEVEL_LEGEND = "Shade shows the current estimated integration status"

# Toolkit gap (round 5): measured on the render, see toolkit()
TOOLKIT_GAP = 92.96   # mm: ink end of "Run workflows" to ink start of the "Run tasks" icon, measured at 150 dpi
RW_INK_R = 0.0      # text_width end minus ink end of "Run workflows" at 32 pt
AS_INK_R = 0.0      # same for "Access services"
TASKS_INK_L = 0.0   # "tasks" icon box to its ink
CLIENTS_INK_L = 0.33  # "clients" icon box to its ink (measured, full icon height)
REF_INK = 3.38        # round 5: the formula gap minus the measured reference gap (ink of text and icon)


def card(x, y, w, h, fill=TINT, r=14.0):
    return f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="{r}" fill="{fill}"/>'


def arrow(x1, y1, x2, y2, colour=TEAL, w=1.4, hd=4.0):
    a = math.atan2(y2 - y1, x2 - x1)
    l1 = (x2 - hd * math.cos(a - 0.5), y2 - hd * math.sin(a - 0.5))
    l2 = (x2 - hd * math.cos(a + 0.5), y2 - hd * math.sin(a + 0.5))
    return (f'<path d="M{x1:.1f} {y1:.1f}L{x2:.1f} {y2:.1f}M{l1[0]:.1f} {l1[1]:.1f}L{x2:.1f} {y2:.1f}'
            f'L{l2[0]:.1f} {l2[1]:.1f}" stroke="{colour}" stroke-width="{w}" fill="none" '
            f'stroke-linecap="round" stroke-linejoin="round"/>')


def label(x, y, s, fill=ON_DARK_MUTED):
    return text(x, y, s.upper(), 20, fill, 700, spacing=1.2)


# --- Header band ---------------------------------------------------------------------------------
def header_band() -> tuple[str, float]:
    hb = 262.0
    b = [f'<defs><linearGradient id="hg" x1="0" y1="0" x2="0.35" y2="1">'
         f'<stop offset="0" stop-color="{ROYAL}"/><stop offset="1" stop-color="{ROYAL_DEEP}"/>'
         f'</linearGradient></defs>',
         f'<rect width="{W}" height="{hb}" fill="url(#hg)"/>',
         network(M + 260, 0, W - M - 260, 80, 30, seed=5, link=120, dot=2.6, opacity=0.5)]
    s, lw, lh = logo("eoc/logo_elixir_on_cloud_lockup_night.svg", M, 32, w=190)
    b.append(s)
    y = 32 + lh + 15
    b.append(text(M, y, "A service of the ELIXIR Compute Platform · GA4GH Driver Project", 26, ON_DARK_MUTED))
    s, y = para(M, y + 31, "Blueprints for standards-based compute federation in the life sciences.",
                70, 610, WHITE, 600, lead=1.12)  # breaks before "in the life sciences"
    b.append(s)
    # vision on one line (round 8)
    b.append(text(M, y + 22, " ".join(VISION), 34, ON_DARK))
    # commitments in one row (round 5): Open-source, Vendor-agnostic, Standards-based, Agent-ready
    order = ["open", "vendor", "standards", "agent"]
    items = sorted(COMMITMENTS, key=lambda c: order.index(c[0]))
    cy0 = hb - 42
    colw = CW / 4
    b.append(f'<path d="M{M} {cy0 - 16}H{W - M}" stroke="#FFFFFF" stroke-opacity="0.18" stroke-width="0.8"/>')
    for i, (ic, title, qual) in enumerate(items):
        cx = M + i * colw
        b.append(icon(ic, cx, cy0 - 4, 22, ORANGE, 1.8))
        b.append(text(cx + 28, cy0 + 7, title, 30, WHITE, 600))
        b.append(text(cx + 28, cy0 + 18, qual, 20, ON_DARK_MUTED))
    return "".join(b), hb


# --- Wide containers (as on the flyer back) -------------------------------------------------------
def title_row(x, y, w, title, line) -> tuple[str, float]:
    """Title (60 pt) with its line (28 pt) beside it; returns svg and the content top."""
    base = y + P + cap(60)
    s = (text(x + P, base, title, 60, WHITE, 700)
         + text(x + P + text_width(title, 60, 700) + 12, base, line, 28, ON_DARK))
    return s, base + 14


def bottom_line(x, y, h, s) -> str:
    return text(x + P, y + h - P - DESC, s, 28, WHITE, 600, italic=True)


def logo_box(x, cy, rel, h, png_file=False) -> tuple[str, float]:
    """A full logo on a white box of height `h` (the integration chip height); returns svg, width."""
    lh = h * 0.6
    if png_file:
        import struct
        data = logopaths.png(rel).read_bytes()
        pw, ph = struct.unpack(">II", data[16:24])
        lw = lh * pw / ph
    else:
        lw = lh * logo_ratio(rel)
    pad = (h - lh) / 2
    w = lw + 2 * pad
    out = (f'<rect x="{x:.2f}" y="{cy - h / 2:.2f}" width="{w:.2f}" height="{h:.2f}" rx="{h * 0.22:.2f}" '
           f'fill="#FFFFFF"/>')
    if png_file:
        out += png(rel, x + pad, cy - lh / 2, lw, lh)
    else:
        out += logo(rel, x + pad, cy - lh / 2, h=lh)[0]
    return out, w


def toolkit(x, y, w, h) -> str:
    b = [card(x, y, w, h, ROYAL)]
    s, ct = title_row(x, y, w, *PILLARS[0][:2])
    b.append(s)
    px = x + P
    ly = ct + cap(20)
    rows = [ly + 8, ly + 40]
    # Standard families: full GA4GH and OpenID Foundation logos, boxes as high as the chips
    std = [("partners/ga4gh.svg", False), ("openid-foundation-logo.png", True)]
    def label_w(t):
        return text_width(t.upper(), 20, 700) + 1.2 * (len(t) - 1)
    # each section is as wide as its widest content, its header included
    std_w = max([logo_box(0, 0, rel, CHIP, pf)[1] for rel, pf in std] + [label_w("Standard families")])
    aux_w = max(22 + max(text_width(item, 32, 600) for _, item in AUXILIARY),
                CLIENTS_INK_L + label_w("Auxiliary tooling"))
    # Round 6: one gap g for all five horizontal gaps (the round-5 rule, 92.96 mm, scaled down
    # proportionally so that the third section fits): reference ("Run workflows" ink end -> "Run
    # tasks" icon ink), "Access services" -> separator 1 -> "Clients" icon, auxiliary list ->
    # separator 2 -> standards boxes. Solve for g so the boxes end on the right padding.
    rw = text_width("Run workflows", 32, 600)
    as_ = text_width("Access services", 32, 600)
    fixed = 30 + rw - REF_INK + 30 + as_ - CLIENTS_INK_L + aux_w + std_w
    # Round 7: each of the five gaps is 75 % of the round-6 value, so the Standard families
    # section ends short of the right padding.
    g = 0.75 * (x + w - P - px - fixed) / 5
    pitch = 30 + rw + g - REF_INK
    for i, (cat, ic, capn, iface) in enumerate(CORE):
        cx, cy = px + (i % 2) * pitch, rows[i // 2]
        col = COLOUR[cat]
        b.append(icon(ic, cx, cy, 22, col, 1.8))
        b.append(text(cx + 30, cy + 9, capn, 32, WHITE, 600))
        b.append(text(cx + 30, cy + 21, iface, 24, col, 700))
    s1 = px + pitch + 30 + as_ + g
    ax = s1 + g - CLIENTS_INK_L
    s2 = ax + aux_w + g
    sx = s2 + g
    for lx in (s1, s2):
        b.append(f'<path d="M{lx:.2f} {ly - cap(20):.2f}V{rows[1] + 22:.2f}" stroke="{ON_DARK_MUTED}" '
                 f'stroke-width="0.8"/>')
    b.append(label(px, ly, "Core services"))
    b.append(label(ax + CLIENTS_INK_L, ly, "Auxiliary tooling"))
    b.append(label(sx, ly, "Standard families"))
    for i, (ic, item) in enumerate(AUXILIARY):
        ay = ly + 8 + i * 21
        b.append(icon(ic, ax, ay, 16, ON_DARK, 1.8))
        b.append(text(ax + 22, ay + 8 + cap(32) / 2, item, 32, ON_DARK, 600))
    for i, (rel, pf) in enumerate(std):
        cy = ly + 8 + CHIP / 2 + i * (CHIP + 4.0)
        b.append(logo_box(sx, cy, rel, CHIP, pf)[0])
    b.append(bottom_line(x, y, h, PLUG_IN))
    return "".join(b)


def trust(x, y, w, h) -> str:
    b = [card(x, y, w, h, ROYAL)]
    s, ct = title_row(x, y, w, *PILLARS[1][:2])
    b.append(s)
    top, bot = ct, y + h - P
    hl = (bot - top) / 2
    cy = top + hl
    b.append(wedge(x + P, cy, w - 2 * P, hl, hl * 0.5, "trustp"))
    step = (w - 2 * P) / 3
    for i, (ic, hd, det) in enumerate(TRUST_STEPS):
        sx = x + P + 14 + i * step
        b.append(icon(ic, sx, cy - 11, 22, ROYAL, 1.9))
        b.append(text(sx + 30, cy - 1.5, hd, 32, ROYAL, 700))
        b.append(text(sx + 30, cy + 10.5, det, 24, GREY))
    return "".join(b)


def testbed(x, y, w, h) -> str:
    b = [card(x, y, w, h, ROYAL)]
    s, ct = title_row(x, y, w, *PILLARS[2][:2])
    b.append(s)
    t = STOP          # ink height; layout uses the ink, not the icon box
    box = t / 0.75
    inset = 40.0
    nw = (w - 2 * P - 2 * inset) / 4
    cyc = ct + t / 2
    centres = [x + P + inset + nw * (i + 0.5) for i in range(4)]
    for i, ((ic, lab, col), cx) in enumerate(zip(CHAIN, centres)):
        if ic is None:
            b.append(nodes_icon(cx, cyc, t, col, 1.2))  # its drawing is about its size
        else:
            b.append(icon(ic, cx - box / 2, cyc - box / 2, box, col, 1.3))
        b.append(text(cx, cyc + t / 2 + 5 + cap(30), lab, 30, WHITE, 600, "middle"))
        if i < 3:
            x1, x2 = cx + t / 2 + 8, centres[i + 1] - t / 2 - 8
            cut = (x2 - x1) * 0.1  # 80 % of the length, equally at both ends (as on the flyer)
            b.append(arrow(x1 + cut, cyc, x2 - cut, cyc))
            b.append(text((x1 + x2) / 2, cyc - 5, HOPS[i], 22, TEAL, 700, "middle"))
    ch, cg = CHIP, 4.0
    cyy = cyc + t / 2 + 5 + cap(30) + 8 + ch / 2
    for idx, keys in GROUPS.items():
        n = len(keys)
        x0 = centres[idx] - (n * ch + (n - 1) * cg) / 2 + ch / 2
        for j, k in enumerate(keys):
            mx = x0 + j * (ch + cg)
            b.append(chip(mx, cyy, ch) + logomark(k, mx, cyy, ch * 0.72))
    bh = 13.0  # LS Login button, same size as before, under the Portal stop
    b.append(png("ls-login-button-grey-wide.png", centres[0] - bh * 2.25, cyy - bh / 2, bh * 4.5, bh))
    b.append(bottom_line(x, y, h, TESTBED_LINE))
    return "".join(b)


# --- Row 4: Running today | Federation status ---------------------------------------------------
def running(x, y, w, h) -> str:
    b = [card(x, y, w, h, "#FFFFFF")]
    px = x + P
    b.append(text(px, y + P + cap(48), "Running today", 48, ROYAL, 700))
    my = y + P + cap(48) + 12
    mh = y + h - P - my
    mw = 222.0
    mx = px
    m = Map(mx, my, mw, mh, extent=(-6.0, 36.0, 32.0, 63.0))
    b.append(f'<rect x="{mx}" y="{my:.1f}" width="{mw}" height="{mh:.1f}" rx="10" fill="{ROYAL}"/>')
    b.append(m.countries({k: ("#2A8AA3", "#02304B") for k in ("FI", "CZ", "DE", "FR")}
                         | {"NL": ("#1B5F7E", "#02304B"), "GR": ("#1B5F7E", "#02304B")},
                         ("#124A68", "#02304B"), 0.6))
    hub = m.xy(24.66, 60.21)
    for lon, lat, _, kind in SITES:
        qx, qy = m.xy(lon, lat)
        if (lon, lat) != (24.66, 60.21):
            cx_, cy_ = (hub[0] + qx) / 2 + 20, (hub[1] + qy) / 2 - 8
            op = "0.4" if kind == "onboarding" else "0.8"
            b.append(f'<path d="M{hub[0]:.1f} {hub[1]:.1f}Q{cx_:.1f} {cy_:.1f} {qx:.1f} {qy:.1f}" '
                     f'stroke="{TEAL}" stroke-width="1.1" fill="none" opacity="{op}"/>')
    lead = 20 * PT * 1.25
    for lon, lat, lines, kind in SITES:
        qx, qy = m.xy(lon, lat)
        if kind == "node":
            b.append(f'<circle cx="{qx:.1f}" cy="{qy:.1f}" r="4" fill="{ORANGE}" stroke="#FFFFFF" stroke-width="0.8"/>')
        elif kind == "commercial":
            b.append(f'<rect x="{qx - 3.6:.1f}" y="{qy - 3.6:.1f}" width="7.2" height="7.2" fill="{ORANGE}" '
                     f'stroke="#FFFFFF" stroke-width="0.8" transform="rotate(45 {qx:.1f} {qy:.1f})"/>')
        else:
            b.append(f'<circle cx="{qx:.1f}" cy="{qy:.1f}" r="4" fill="none" stroke="{ORANGE}" stroke-width="1.4"/>')
        if lon < 3:        # France: left of its pin, below the Netherlands label
            for i, line in enumerate(lines):
                b.append(text(qx - 7, qy + 2.5 + i * lead, line, 20, WHITE, 600, "end"))
        elif lon < 6:      # Netherlands: left of the pin, above the France label
            for i, line in enumerate(lines):
                b.append(text(qx - 7, qy - 2 - (len(lines) - 1 - i) * lead, line, 20, WHITE, 600, "end"))
        elif lat < 40:     # Greece: left of the pin
            for i, line in enumerate(lines):
                b.append(text(qx - 7, qy - 2 + i * lead, line, 20, WHITE, 600, "end"))
        elif lat < 51:     # Czech Republic: below its pin
            b.append(text(qx - 10, qy + 13, lines[0], 20, WHITE, 600))
        elif lat > 58:     # Finland: left of the pin
            b.append(text(qx - 7, qy + 2.5, lines[0], 20, WHITE, 600, "end"))
        else:              # Germany: right of the pin
            b.append(text(qx + 7, qy + 2.5, lines[0], 20, WHITE, 600))
    fx = mx + mw + 18
    step = 38.0
    blk = 2 * step + cap(56) + 11  # cap top of the first number .. baseline of the last label
    top0 = my + mh / 2 - blk / 2
    for i, (num, lab) in enumerate(FIGURES):
        top = top0 + i * step
        b.append(text(fx, top + cap(56), num, 56, TEAL, 700))
        b.append(text(fx, top + cap(56) + 11, lab, 22, GREY, 600))
    # round 6: three steps down the poster's 2-pt ladder (22 -> 20 -> 18 -> 16 pt), in the lower
    # right corner with a smaller inset than the padding
    b.append(text(x + w - AS_OF_INSET, y + h - AS_OF_INSET, AS_OF, AS_OF_PT, MUTED, 400, "end"))
    return "".join(b)


def federation_status(x, y, w, h) -> str:
    """The federation wheel: 4 groups of 3 items; shade = current integration level (WHEEL_GROUPS)."""
    b = [card(x, y, w, h)]
    b.append(text(x + P, y + P + cap(48), "Federation status", 48, ROYAL, 700))
    leg_y = y + h - P
    top = y + P + cap(48) + 10
    cx, cy = x + w / 2, (top + leg_y - 10) / 2
    r0, r1, r2 = 26.0, 44.0, 47.5  # ring and the outer group arc
    item_gap, group_gap = 0.025, 0.11

    def p(r, a):
        return cx + r * math.cos(a), cy + r * math.sin(a)

    def arc_path(ra, a0, a1):
        (x0, y0), (x1, y1) = p(ra, a0), p(ra, a1)
        return f'M{x0:.2f} {y0:.2f}A{ra} {ra} 0 0 1 {x1:.2f} {y1:.2f}'

    span = 2 * math.pi / 4
    for g, (gname, items) in enumerate(WHEEL_GROUPS):
        g0 = -math.pi / 2 + g * span + group_gap / 2
        g1 = -math.pi / 2 + (g + 1) * span - group_gap / 2
        seg = (g1 - g0) / 3
        for i, (_, lvl) in enumerate(items):
            a0, a1 = g0 + i * seg + item_gap / 2, g0 + (i + 1) * seg - item_gap / 2
            (x0, y0), (x1, y1), (x2, y2), (x3, y3) = p(r1, a0), p(r1, a1), p(r0, a1), p(r0, a0)
            b.append(f'<path d="M{x0:.2f} {y0:.2f}A{r1} {r1} 0 0 1 {x1:.2f} {y1:.2f}L{x2:.2f} {y2:.2f}'
                     f'A{r0} {r0} 0 0 0 {x3:.2f} {y3:.2f}Z" fill="{LEVEL_FILL[lvl]}" stroke="{TEAL}" '
                     f'stroke-width="0.5"/>')
        b.append(f'<path d="{arc_path(r2, g0, g1)}" stroke="{ROYAL}" stroke-width="1.6" fill="none" '
                 f'stroke-linecap="round"/>')
        # group list beside its quadrant: name, then the items clockwise, each with its shade
        right = g in (0, 1)
        lx = cx + (r2 + 12) if right else cx - (r2 + 12)
        anchor = "start" if right else "end"
        gy = cy - 52 if g in (0, 3) else cy + 12
        b.append(text(lx, gy + cap(24), gname, 24, ROYAL, 700, anchor))
        for i, (iname, lvl) in enumerate(items):
            iy = gy + cap(24) + 11 + i * 10
            sw = 5.0
            sx = lx if right else lx - sw
            b.append(f'<rect x="{sx:.2f}" y="{iy - sw + 0.6:.2f}" width="{sw}" height="{sw}" rx="1" '
                     f'fill="{LEVEL_FILL[lvl]}" stroke="{TEAL}" stroke-width="0.5"/>')
            tx = lx + sw + 3 if right else lx - sw - 3
            b.append(text(tx, iy, iname, 20, GREY, 600, anchor))
    b.append(text(cx, cy - 1, "Federation", 20, ROYAL, 700, "middle"))
    b.append(text(cx, cy + 7.5, "of federations", 20, MUTED, 400, "middle"))
    # legend: the four shades and one line
    sw = 8.0
    lw_ = 4 * sw + 3 * 1.5 + 5 + text_width(LEVEL_LEGEND, 24)
    lx0 = cx - lw_ / 2
    for i, fill in enumerate(LEVEL_FILL):
        b.append(f'<rect x="{lx0 + i * (sw + 1.5):.2f}" y="{leg_y - sw:.2f}" width="{sw}" height="{sw}" '
                 f'rx="1.2" fill="{fill}" stroke="{TEAL}" stroke-width="0.5"/>')
    b.append(text(lx0 + 4 * sw + 3 * 1.5 + 5, leg_y - 1, LEVEL_LEGEND, 24, GREY))
    return "".join(b)


# --- Call to action and footer --------------------------------------------------------------------
def bubble_at(x, y, w, h, fill, tip_x, tail, r=6.0, feet=None) -> str:
    """Speech bubble whose pointer runs straight down to `tip_x`; `feet` = (left, right) x of the
    pointer base, if not symmetric."""
    half = tail * 0.45
    # the pointer base never reaches into the rounded corners (round 7: pointers sit near the left edge)
    b0, b1 = feet or (max(tip_x - half, x + r), min(tip_x + half, x + w - r))
    yb = y + h
    return (f'<path d="M{x + r:.3f} {y:.3f}H{x + w - r:.3f}A{r} {r} 0 0 1 {x + w:.3f} {y + r:.3f}'
            f'V{yb - r:.3f}A{r} {r} 0 0 1 {x + w - r:.3f} {yb:.3f}H{b1:.3f}L{tip_x:.3f} {yb + tail:.3f}'
            f'L{b0:.3f} {yb:.3f}H{x + r:.3f}A{r} {r} 0 0 1 {x:.3f} {yb - r:.3f}V{y + r:.3f}'
            f'A{r} {r} 0 0 1 {x + r:.3f} {y:.3f}Z" fill="{fill}"/>')


CTA_ICON = 28.0        # round 6: 40 % larger than 20 mm
CTA_VERB_GAP = 9.99    # icon ink bottom to verb ink top, measured on the round-5 render (kept)
CTA_QR_GAP = 14.22     # verb ink right edge to QR code, measured next to "Deploy" (round 5)
VERB_INK_R = {"Deploy": 0.0, "Integrate": 0.51, "Run": 0.85}  # text_width end minus ink end (render)
VERB_INK_L = {"Deploy": 1.14, "Integrate": 1.23, "Run": 1.18}  # ink start minus text start (render)
GAP_FIX = 0.50         # computed vs measured icon-ink-to-verb gap (render)
ICON_INK = {           # ink top and bottom of each CTA icon in its 24-unit box (stroke included)
    "operators": (3.1, 20.9), "integrators": (5.1, 18.9), "researchers": (2.1, 21.9)}
ICON_INK_X = {         # ink left and right of each CTA icon in its 24-unit box (render, round 7)
    "operators": (3.20, 20.91), "integrators": (3.16, 20.87), "researchers": (3.87, 20.27)}


# Round 8: the hand layout of the CTA (edited in the SVG on 13 Dec 2026), mirrored literally.
# Per group: bubble (x, y, pointer tip x, left and right foot x), quote offset from its computed spot,
# icon (x, y, scale x, scale y, stroke width), verb baseline start (x, y), QR origin (x, y).
CTA_HAND = {
    "operators": ((106.1595, 1010.0547, 150.9465, 146.8965, 154.9965), (58.1595, 5.2917),
                  (136.94653, 1043.4652, 1.1667, 1.1667, 1.8), (166.56992, 1088.3879), (171.9139, 1042.1261)),
    "integrators": ((354.4925, 1010.0547, 399.2795, 395.2295, 403.3295), (58.1595, 5.2917),
                    (385.27953, 1044.0541, 1.1667, 1.1667, 1.8), (407.939, 1088.3879), (420.24686, 1042.1261)),
    "researchers": ((602.8265, 1010.0547, 647.3715, 643.3215, 651.4215), (58.1595, 5.2917),
                    (632.18365, 1042.6524, 1.2858149, 1.2834444, 1.63476), (672.57941, 1088.3879),
                    (668.58161, 1042.1261)),
}
CTA_QR_MODULE = 1.0984  # mm per QR module


def call_to_action(y, style=STYLE) -> tuple[str, float]:
    """Three groups, each a speech bubble over its icon and QR code side by side, with the verb below
    (the hand layout, round 8, see CTA_HAND). Round-7 parameters: `poster_r7_final.py`."""
    b = []
    size = 26.0
    while max(quote_width(q_, size, style) for _, _, q_, _ in PERSONAS) + 26 > (CW - 40) / 3:
        size -= 0.5
    bw = max(quote_width(q_, size, style) for _, _, q_, _ in PERSONAS) + 26
    bh, tail = 22.0, 9.0
    end = y
    for i, (key, _, quote, verb) in enumerate(PERSONAS):
        (bx, by, tip, f0, f1), (qdx, qdy), (ix, iy, sx, sy, sw), (vx, vy), (qx, qy) = CTA_HAND[key]
        b.append(bubble_at(bx, by, bw, bh, TINT, tip, tail, feet=(f0, f1)))
        gx = M + i * CW / 3
        base = y + bh / 2 + cap(size) / 2 + 0.8
        b.append(quote_line(gx + qdx + bw / 2, base + qdy, quote, size, ROYAL, style, "middle"))
        b.append(f'<g transform="matrix({sx},0,0,{sy},{ix},{iy})" fill="none" stroke="{TEAL}" '
                 f'stroke-width="{sw}" stroke-linecap="round" stroke-linejoin="round">{ICONS[key]}</g>')
        b.append(text(vx, vy, verb, 34, ORANGE, 700))
        n = len(list(segno.make(URLS[key], error="m", micro=False).matrix))
        b.append(qr(URLS[key], qx, qy, n * CTA_QR_MODULE, ROYAL))
        end = max(end, vy, qy + n * CTA_QR_MODULE)
    return "".join(b), end


def footer(top, height) -> str:
    """Dark band, left-aligned: ELIXIR logo and EU emblem with the funding sentence beside them
    (round 8); below, the contact line as on the flyer."""
    b = [f'<rect x="0" y="{top}" width="{W}" height="{height}" fill="{ROYAL}"/>']
    lh, size, contact = 30.0, 22.0, 30.0
    ly = top + 14
    b.append(funding_block(M, ly, lh, size, ON_DARK_MUTED, W - M, 14.0,
                           "elixir/ELIXIR_logo_negative_orange.svg"))
    b.append(text(M, ly + lh + 12 + cap(contact), CONTACT, contact, WHITE, 600, preserve=True))
    return "".join(b)


def poster(style=STYLE) -> str:
    b = []
    s, hb = header_band()
    b.append(s)
    y = hb + 18
    for fn, h in ((toolkit, 164.0), (trust, 122.0), (testbed, 168.0)):
        b.append(fn(M, y, CW, h))
        y += h + ROW_GAP
    h4 = 205.0
    pw = (CW - GAP) / 2
    b.append(running(M, y, pw, h4))
    b.append(federation_status(M + pw + GAP, y, pw, h4))
    y += h4 + 14
    b.append(f'<path d="M{M} {y:.1f}H{W - M}" stroke="{LINE}" stroke-width="0.8"/>')  # spacer
    s, end = call_to_action(y + 14, style)
    b.append(s)
    fh = 80.0
    b.append(footer(H - fh, fh))
    return doc(W, H, "".join(b))


if __name__ == "__main__":
    import sys
    # optional target path (the hand-edited poster master is kept apart from out/; build elsewhere to
    # compare before replacing it)
    target = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parents[1] / "out" / "poster-a0.svg"
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(poster(), encoding="utf-8")
    print("ok")
