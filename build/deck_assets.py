"""Deck graphics (round 2): SVG masters in out/deck-assets/, drawn from the poster and flyer sources.

Graphics carry no words (13 Dec 2026): labels, figures and captions are native text in the
deck (build/deck.py). Allowed inside: logos, logomarks, the LS Login button, QR codes, icons,
arrows, the Trust band, the map and the wheel shapes. Every size and inner position comes from the
layout table of build/deck.py, so the native labels line up with the graphics.

Units are points (the SVG viewBox is in pt). Logos with no SVG (LS Login button, Life Science RI,
IIAP NAS RA, OpenID Foundation) are embedded as PNG in their SVG master, as on the poster.

    .venv/bin/python build/deck_assets.py     # writes out/deck-assets/*.svg
    build/deck_assets.sh                      # renders out/deck-assets/*.png (Inkscape, 300 dpi)
"""

from __future__ import annotations

import math
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import kit  # noqa: E402
import logopaths  # noqa: E402
from kit import (ICONS, ORANGE, ROYAL, TEAL, TINT, icon, logo, logo_ratio,  # noqa: E402
                 logomark, png, qr)
from flyer import (AUXILIARY, CHAIN, COMMITMENTS, CORE, ELIXIR_CLEAR, EU_EMBLEM, GROUPS,  # noqa: E402
                   ON_DARK, PERSONAS, TRUST_STEPS, URLS, chip, nodes_icon, wedge)
from poster import LEVEL_FILL, SITES, WHEEL_GROUPS, arrow  # noqa: E402
import deck  # noqa: E402
from deck import L, PARTNERS, snap  # noqa: E402

OUT = deck.ASSETS
WHITE = "#FFFFFF"
NS = ('xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" '
      'xmlns:inkscape="http://www.inkscape.org/namespaces/inkscape" '
      'xmlns:sodipodi="http://sodipodi.sourceforge.net/DTD/sodipodi-0.dtd" '
      'xmlns:rdf="http://www.w3.org/1999/02/22-rdf-syntax-ns#" xmlns:cc="http://creativecommons.org/ns#" '
      'xmlns:dc="http://purl.org/dc/elements/1.1/" xmlns:serif="http://www.serif.com/"')
WRITTEN: list[tuple[str, float, float]] = []


def save(name: str, w: float, h: float, body: str) -> None:
    """SVG master of `w` x `h` pt, transparent; Inkscape renders it at 300 dpi of that size."""
    w, h = snap(w), snap(h)
    svg = f'<svg {NS} width="{w:.3f}pt" height="{h:.3f}pt" viewBox="0 0 {w:.3f} {h:.3f}">{body}</svg>\n'
    (OUT / f"{name}.svg").write_text(svg, encoding="utf-8")
    WRITTEN.append((name, w, h))


def png_ratio(rel: str) -> float:
    data = logopaths.png(rel).read_bytes()
    pw, ph = struct.unpack(">II", data[16:24])
    return pw / ph


def ink_icon(name: str, size: float, colour: str, width: float = 1.8) -> str:
    """A kit icon filling a `size` box (24-unit grid, round caps), as on the poster."""
    return icon(name, 0, 0, size, colour, width)


# --- Logos -------------------------------------------------------------------------------------
def lockups() -> None:
    rel = "eoc/logo_elixir_on_cloud_lockup.svg"  # day version
    w = L["title_lockup"]["w"]
    save("lockup-title", w, w / logo_ratio(rel), logo(rel, 0, 0, w=snap(w))[0])
    # last slide: the On-Cloud wordmark (day), since the template shows the ELIXIR logo beside it
    rel = "eoc/logo_elixir_on_cloud.svg"
    w = L["final"]["wordmark_w"]
    save("wordmark-final", w, w / logo_ratio(rel), logo(rel, 0, 0, w=snap(w))[0])


def logo_chip(name: str, rel: str, h: float, png_file: bool) -> None:
    """Full logo on a white rounded box of height `h` (poster logo_box)."""
    lh = h * 0.6
    lw = lh * (png_ratio(rel) if png_file else logo_ratio(rel))
    pad = (h - lh) / 2
    w = snap(lw + 2 * pad)
    b = f'<rect x="0" y="0" width="{w:.3f}" height="{h:.3f}" rx="{h * 0.22:.3f}" fill="#FFFFFF"/>'
    b += png(rel, pad, pad, lw, lh) if png_file else logo(rel, pad, pad, h=lh)[0]
    save(name, w, h, b)


def partners() -> None:
    for (name, src, kind), (_, w, h) in zip(PARTNERS, deck.ack_sizes()):
        if kind == "png":
            body = png(src, 0, 0, w, h)
        elif kind == "svg-ext":
            body = genxt_fixed(w, h)
        else:
            body = logo(src, 0, 0, w=w, h=h)[0]
        save(name, w, h, body)


def funding_logos() -> None:
    """ELIXIR logo, then the EU emblem at the same height after the ELIXIR clear space (round 8)."""
    h = L["ack"]["funding_h"]
    s, lw, _ = logo("elixir/ELIXIR_logo_standard.svg", 0, 0, h=h)
    ex = lw + ELIXIR_CLEAR * h
    s2, ew, _ = logo(EU_EMBLEM, ex, 0, h=h)
    save("funding-logos", ex + ew, h, s + s2)


def ls_login() -> None:
    h = L["trust"]["button_h"]
    save("ls-login-button", h * 4.5, h, png("ls-login-button-grey-wide.png", 0, 0, snap(h * 4.5), h))


# --- Slide 2: data can't move, analyses can ------------------------------------------------------
def why() -> None:
    g = L["why"]
    hx, hy = g["hub"]
    r, s, br = g["hub_r"], g["site"], g["badge_r"]
    xs = [hx + (i - 1.5) * g["site_dx"] for i in range(4)]
    sy = g["site_y"]
    b = []
    for x in xs:  # the analysis travels to every site and arrives on top of the badge on its tile
        bx, by = x + s / 2 - 4, sy - s / 2 + 4
        tx, ty = bx, by - (br + 3) - g["arrow_gap"]  # every tip the same distance above its badge
        a = math.atan2(ty - hy, tx - hx)
        x1, y1 = hx + (r + 10) * math.cos(a), hy + (r + 10) * math.sin(a)
        b.append(arrow(x1, y1, tx, ty, TEAL, 2.4, 10.0))
    b.append(f'<circle cx="{hx}" cy="{hy}" r="{r}" fill="{TEAL}"/>')
    b.append(icon("tasks", hx - 22, hy - 22, 44, WHITE, 1.8))
    for x in xs:  # each site holds its data (royal tile, as the poster's dark containers)
        b.append(f'<rect x="{x - s / 2:.2f}" y="{sy - s / 2:.2f}" width="{s}" height="{s}" rx="{s * 0.2:.2f}" '
                 f'fill="{ROYAL}"/>')
        b.append(icon("data", x - 24, sy - 24, 48, WHITE, 1.8))
        bx, by = x + s / 2 - 4, sy - s / 2 + 4  # the analysis has arrived: teal badge on the tile
        b.append(f'<circle cx="{bx:.2f}" cy="{by:.2f}" r="{br + 3}" fill="#FFFFFF"/>')
        b.append(f'<circle cx="{bx:.2f}" cy="{by:.2f}" r="{br}" fill="{TEAL}"/>')
        b.append(icon("tasks", bx - 12, by - 12, 24, WHITE, 2.0))
    save("why-analyses-travel", g["w"], g["h"], "".join(b))


# --- Slide 5: commitments; slide 6: toolkit; slide 7: trust; slide 11: personas -----------------
def icons() -> None:
    for ic, _, _ in COMMITMENTS:
        sz = L["commit"]["icon"]
        save(f"commit-{ic}", sz, sz, ink_icon(ic, snap(sz), ORANGE))
    for cat, ic, _, _ in CORE:
        sz = L["toolkit"]["icon"]
        save(f"toolkit-{ic}", sz, sz, ink_icon(ic, snap(sz), TEAL if cat == "compute" else ORANGE))
    for ic, _ in AUXILIARY:
        sz = L["toolkit"]["aux_icon"]
        save(f"toolkit-{ic}", sz, sz, ink_icon(ic, snap(sz), ON_DARK))
    for ic, _, _ in TRUST_STEPS:
        sz = L["trust"]["icon"]
        save(f"trust-{ic}", sz, sz, ink_icon(ic, snap(sz), ROYAL, 1.9))
    for key, _, _, _ in PERSONAS:
        sz = L["cta"]["icon"]
        save(f"persona-{key}", sz, sz, ink_icon(key, snap(sz), TEAL, 1.8))
    for key, _, _, _ in PERSONAS:
        sz = snap(L["cta"]["qr"])
        save(f"qr-{key}", sz, sz, qr(URLS[key], 0, 0, sz, ROYAL))


def toolkit_chips() -> None:
    h = L["toolkit"]["chip"]
    logo_chip("chip-ga4gh", "partners/ga4gh.svg", h, False)
    logo_chip("chip-openid", "openid-foundation-logo.png", h, True)


def trust_band() -> None:
    tg = deck.trust_geom()
    h = snap(2 * tg["hl"])
    save("trust-band", tg["bw"], h, wedge(0, h / 2, tg["bw"], h / 2, h / 2 * L["trust"]["narrow"], "trustd"))


# --- Slide 8: testbed --------------------------------------------------------------------------
def testbed() -> None:
    g = L["testbed"]
    tg = deck.testbed_geom()
    px, py, pw, ph = tg["png"]
    t = tg["t"]
    box = t / 0.75
    cyc = g["cyc"] - py
    b = []
    for (ic, _, col), cx in zip(CHAIN, tg["centres"]):
        cx -= px
        if ic is None:
            b.append(nodes_icon(cx, cyc, t, col, 1.2 / 26.5 * t))
        else:
            b.append(icon(ic, cx - box / 2, cyc - box / 2, box, col, 1.3))
    for x1, x2 in tg["arrows"]:
        b.append(arrow(x1 - px, cyc, x2 - px, cyc, TEAL, g["arrow_w"], g["arrow_hd"]))
    save("testbed-chain", pw, ph, "".join(b))
    ch, cg = g["chip"], g["chip_gap"]
    for name, idx in (("testbed-orchestrators", 1), ("testbed-nodes", 3)):
        keys = GROUPS[idx]
        w = deck.chip_row_w(len(keys))
        b = [chip(ch / 2 + j * (ch + cg), ch / 2, ch) + logomark(k, ch / 2 + j * (ch + cg), ch / 2, ch * 0.72)
             for j, k in enumerate(keys)]
        save(name, w, ch, "".join(b))


# --- Slide 9: running today (poster running(), scaled; labels native) ---------------------------
def running_map() -> None:
    g = L["map"]
    w, h = snap(g["w"]), snap(g["h"])
    k = g["w"] / 222.0  # poster map width (mm) -> deck pt
    m = deck.map_obj()
    b = [f'<rect x="0" y="0" width="{w}" height="{h}" rx="12" fill="{ROYAL}"/>',
         m.countries({c: ("#2A8AA3", "#02304B") for c in ("FI", "CZ", "DE", "FR")}
                     | {"NL": ("#1B5F7E", "#02304B"), "GR": ("#1B5F7E", "#02304B")},
                     ("#124A68", "#02304B"), 0.6 * k)]
    hub = m.xy(24.66, 60.21)
    for lon, lat, _, kind in SITES:
        qx, qy = m.xy(lon, lat)
        if (lon, lat) != (24.66, 60.21):
            cx_, cy_ = (hub[0] + qx) / 2 + 20 * k, (hub[1] + qy) / 2 - 8 * k
            op = "0.4" if kind == "onboarding" else "0.8"
            b.append(f'<path d="M{hub[0]:.1f} {hub[1]:.1f}Q{cx_:.1f} {cy_:.1f} {qx:.1f} {qy:.1f}" '
                     f'stroke="{TEAL}" stroke-width="{1.1 * k:.2f}" fill="none" opacity="{op}"/>')
    for lon, lat, _, kind in SITES:
        qx, qy = m.xy(lon, lat)
        r, sw = 4 * k, 0.8 * k
        if kind == "node":
            b.append(f'<circle cx="{qx:.1f}" cy="{qy:.1f}" r="{r:.2f}" fill="{ORANGE}" stroke="#FFFFFF" '
                     f'stroke-width="{sw:.2f}"/>')
        elif kind == "commercial":
            d = 3.6 * k
            b.append(f'<rect x="{qx - d:.1f}" y="{qy - d:.1f}" width="{2 * d:.2f}" height="{2 * d:.2f}" '
                     f'fill="{ORANGE}" stroke="#FFFFFF" stroke-width="{sw:.2f}" '
                     f'transform="rotate(45 {qx:.1f} {qy:.1f})"/>')
        else:
            b.append(f'<circle cx="{qx:.1f}" cy="{qy:.1f}" r="{r:.2f}" fill="none" stroke="{ORANGE}" '
                     f'stroke-width="{1.4 * k:.2f}"/>')
    save("running-map", w, h, "".join(b))


# --- Slide 10: federation status (poster federation_status(), shapes only) ----------------------
def wheel() -> None:
    g = L["wheel"]
    r0, r1, r2 = g["r0"], g["r1"], g["r2"]
    k = r2 / 47.5  # poster outer arc radius (mm) -> deck pt
    size = snap(2 * (r2 + 4))
    cx = cy = size / 2
    item_gap, group_gap = 0.025, 0.11

    def p(r, a):
        return cx + r * math.cos(a), cy + r * math.sin(a)

    b = []
    span = 2 * math.pi / 4
    for gi, (_, items) in enumerate(WHEEL_GROUPS):
        g0 = -math.pi / 2 + gi * span + group_gap / 2
        g1 = -math.pi / 2 + (gi + 1) * span - group_gap / 2
        seg = (g1 - g0) / 3
        for i, (_, lvl) in enumerate(items):
            a0, a1 = g0 + i * seg + item_gap / 2, g0 + (i + 1) * seg - item_gap / 2
            (x0, y0), (x1, y1), (x2, y2), (x3, y3) = p(r1, a0), p(r1, a1), p(r0, a1), p(r0, a0)
            b.append(f'<path d="M{x0:.2f} {y0:.2f}A{r1} {r1} 0 0 1 {x1:.2f} {y1:.2f}L{x2:.2f} {y2:.2f}'
                     f'A{r0} {r0} 0 0 0 {x3:.2f} {y3:.2f}Z" fill="{LEVEL_FILL[lvl]}" stroke="{TEAL}" '
                     f'stroke-width="{0.5 * k:.2f}"/>')
        (x0, y0), (x1, y1) = p(r2, g0), p(r2, g1)
        b.append(f'<path d="M{x0:.2f} {y0:.2f}A{r2} {r2} 0 0 1 {x1:.2f} {y1:.2f}" stroke="{ROYAL}" '
                 f'stroke-width="{1.6 * k:.2f}" fill="none" stroke-linecap="round"/>')
    save("status-wheel", size, size, "".join(b))
    for kind, sq in (("item", g["square"]), ("legend", g["legend_sq"])):
        for lvl, fill in enumerate(LEVEL_FILL):
            sw = 0.5 * k * (5.0 / 8.0 if kind == "item" else 1.0)
            s = snap(sq)
            save(f"level-{lvl}-{kind}", s, s,
                 f'<rect x="{sw / 2:.3f}" y="{sw / 2:.3f}" width="{s - sw:.3f}" height="{s - sw:.3f}" '
                 f'rx="{s * 0.15:.3f}" fill="{fill}" stroke="{TEAL}" stroke-width="{sw:.3f}"/>')


# --- Round 3 (review v5, 13 Dec 2026) -----------------------------------------------------------
PAPER_SLIDE = "#FAFAFA"   # content slide background
SUBTLE = deck.MUTED       # #68747C: braces, the summarising arrow, the blocked arrows
# Lucide (ISC licence, lucide-static 0.460.0, lucide.dev): drawn in our palette with our stroke
LUCIDE = {
    "lucide-cloud": '<path d="M17.5 19H9a7 7 0 1 1 6.71-9h1.79a4.5 4.5 0 1 1 0 9Z"/>',
    "lucide-history": '<path d="M3 12a9 9 0 1 0 9-9 9.75 9.75 0 0 0-6.74 2.74L3 8"/>'
                      '<path d="M3 3v5h5"/><path d="M12 7v5l4 2"/>',
}
# Slide 3: the four work-package themes of the ECP figure, numbers as there (13 Dec):
# (number, theme, icon). Kit icons: "permission" (key, as "What you may do" on Trust), "data".
WP_THEMES = [("WP2", "Access", "permission"), ("WP3", "Data", "data"),
             ("WP4", "Cloud", "lucide-cloud"), ("WP5", "Provenance", "lucide-history")]
PROGRAMME = [("tier-technology", "ELIXIR Tier", "Technology"),
             ("priority-federated-service-delivery", "ELIXIR Priority Area", "Federated Service Delivery")]


def any_icon(name: str, x: float, y: float, size: float, colour: str, width: float = 1.8) -> str:
    if name in LUCIDE:
        s = size / 24
        return (f'<g transform="translate({x:.2f} {y:.2f}) scale({s:.4f})" fill="none" stroke="{colour}" '
                f'stroke-width="{width}" stroke-linecap="round" stroke-linejoin="round">{LUCIDE[name]}</g>')
    return icon(name, x, y, size, colour, width)


def brace(x: float, y0: float, y1: float, d: int, k: float, colour: str, w: float) -> str:
    """Curly brace from (x, y0) to (x, y1); its tip points to x + 2*d*k at mid-height."""
    ym, sx, tx = (y0 + y1) / 2, x + d * k, x + 2 * d * k
    p = (f"M{x:.2f} {y0:.2f}Q{sx:.2f} {y0:.2f} {sx:.2f} {y0 + k:.2f}L{sx:.2f} {ym - k:.2f}"
         f"Q{sx:.2f} {ym:.2f} {tx:.2f} {ym:.2f}Q{sx:.2f} {ym:.2f} {sx:.2f} {ym + k:.2f}"
         f"L{sx:.2f} {y1 - k:.2f}Q{sx:.2f} {y1:.2f} {x:.2f} {y1:.2f}")
    return (f'<path d="{p}" fill="none" stroke="{colour}" stroke-width="{w}" stroke-linecap="round" '
            f'stroke-linejoin="round"/>')


def no_entry(cx: float, cy: float, r: float) -> str:
    d = r * 0.62
    return (f'<circle cx="{cx:.2f}" cy="{cy:.2f}" r="{r:.2f}" fill="{PAPER_SLIDE}" stroke="{ORANGE}" '
            f'stroke-width="2.2"/><path d="M{cx - d:.2f} {cy - d:.2f}L{cx + d:.2f} {cy + d:.2f}" '
            f'stroke="{ORANGE}" stroke-width="2.2" stroke-linecap="round"/>')


def why2() -> None:
    """Slide 2: left, data moved to the analysis (blocked); right, the analysis moved to the data."""
    g = L["why2"]
    w, h = g["w"], g["h"]
    r, s, br, hy, sy = g["hub_r"], g["site"], g["badge_r"], g["hub_y"], g["site_y"]
    b = [f'<path d="M{w / 2:.2f} 8L{w / 2:.2f} {h - 8:.2f}" stroke="{kit.LINE}" stroke-width="1.2"/>']
    for half, cx in enumerate((w / 4, 3 * w / 4)):
        xs = [cx + (i - 1.5) * g["site_dx"] for i in range(4)]
        for x in xs:
            if half == 0:  # data would have to travel up to the analysis: blocked
                fx, fy = x, sy - s / 2 - g["arrow_gap"]
                a = math.atan2(hy - fy, cx - fx)
                tx, ty = cx - (r + 8) * math.cos(a), hy - (r + 8) * math.sin(a)
                b.append(arrow(fx, fy, tx, ty, SUBTLE, 2.0, 8.0))
                b.append(no_entry((fx + tx) / 2, (fy + ty) / 2, g["stop_r"]))
            else:  # the analysis travels to every site and arrives on its tile
                bx, by = x + s / 2 - 3, sy - s / 2 + 3
                tx, ty = bx, by - (br + 3) - g["arrow_gap"]
                a = math.atan2(ty - hy, tx - cx)
                b.append(arrow(cx + (r + 8) * math.cos(a), hy + (r + 8) * math.sin(a), tx, ty, TEAL, 2.2, 8.0))
        b.append(f'<circle cx="{cx:.2f}" cy="{hy}" r="{r}" fill="{TEAL}"/>')
        b.append(icon("tasks", cx - 19, hy - 19, 38, WHITE, 1.8))
        for x in xs:
            b.append(f'<rect x="{x - s / 2:.2f}" y="{sy - s / 2:.2f}" width="{s}" height="{s}" '
                     f'rx="{s * 0.2:.2f}" fill="{ROYAL}"/>')
            b.append(icon("data", x - 16, sy - 16, 32, WHITE, 1.8))
            if half == 1:
                bx, by = x + s / 2 - 3, sy - s / 2 + 3
                b.append(f'<circle cx="{bx:.2f}" cy="{by:.2f}" r="{br + 3}" fill="#FFFFFF"/>')
                b.append(f'<circle cx="{bx:.2f}" cy="{by:.2f}" r="{br}" fill="{TEAL}"/>')
                b.append(icon("tasks", bx - 9, by - 9, 18, WHITE, 2.0))
    save("why-problem-solution", w, h, "".join(b))


def where_geom() -> dict:
    """Slide 3 positions in slide pt (shared by the graphic and the native labels)."""
    g = L["where"]
    rows = g["rows"]
    mid = (rows[0] + rows[-1]) / 2
    ecp_w = g["ecp_h"] * logo_ratio("elixir/Icon_ComputePlatform.svg")
    label_h = 2 * g["ecp_label"] * deck.LH
    top = mid - (g["ecp_h"] + 8 + label_h) / 2
    tx = g["wp_x"] + g["wp_icon"] + g["wp_text_gap"]
    sp = deck.tw(" ", g["wp_theme"], 700)
    text_r = max(tx + deck.tw(n, g["wp_num"], 600) + sp + deck.tw(t, g["wp_theme"], 700)
                 for n, t, _ in WP_THEMES)
    brace_r = snap(text_r + 14)
    ax0, ax1 = brace_r + 2 * 6 + 8, brace_r + 2 * 6 + 8 + 44
    lw = min(g["lockup_w"], g["x"] + g["w"] - (ax1 + 10))
    lh = lw / logo_ratio("eoc/logo_elixir_on_cloud_lockup.svg")
    return dict(mid=mid, ecp=(g["ecp_cx"] - ecp_w / 2, top, ecp_w, g["ecp_h"]),
                ecp_label_top=top + g["ecp_h"] + 8, text_x=tx, text_r=text_r,
                brace_l=g["brace_l"], brace_r=brace_r, arrow=(ax0, ax1),
                lockup=(ax1 + 10, mid - lh / 2, lw, lh))


def programme_icon_png(key: str) -> bytes:
    """Tier / Priority Area icon from ELIXIR's programme_icons.pptx, white surround made transparent."""
    import io
    import zipfile
    from PIL import Image, ImageDraw
    with zipfile.ZipFile(deck.PROGRAMME_PPTX) as z:
        im = Image.open(io.BytesIO(z.read(deck.PROGRAMME_ICONS[key]))).convert("RGBA")
    W, H = im.size
    for seed in ((0, 0), (W - 1, 0), (0, H - 1), (W - 1, H - 1)):
        if im.getpixel(seed)[3] and min(im.getpixel(seed)[:3]) > 235:
            ImageDraw.floodfill(im, seed, (255, 255, 255, 0), thresh=40)
    buf = io.BytesIO()
    im.save(buf, "PNG")
    return buf.getvalue()


def where() -> None:
    """Slide 3: ECP icon, brace, four themes with icons, brace, subtle arrow, EOC lockup;
    ELIXIR Tier and Priority Area icons below. Words are native text on the slide."""
    import base64
    g, q = L["where"], where_geom()
    ox, oy = g["x"], g["y"]
    b = []
    ex, ey, ew, eh = q["ecp"]
    b.append(logo("elixir/Icon_ComputePlatform.svg", ex - ox, ey - oy, h=eh)[0])
    y0, y1 = g["brace_top"] - oy, g["brace_bot"] - oy
    b.append(brace(q["brace_l"] + 12 - ox, y0, y1, -1, 6, SUBTLE, 1.6))
    for (num, theme, ic), ry in zip(WP_THEMES, g["rows"]):
        sz = g["wp_icon"]
        b.append(any_icon(ic, g["wp_x"] - ox, ry - sz / 2 - oy, sz, TEAL, 1.9))
    b.append(brace(q["brace_r"] - ox, y0, y1, 1, 6, SUBTLE, 1.6))
    a0, a1 = q["arrow"]
    b.append(arrow(a0 - ox, q["mid"] - oy, a1 - ox, q["mid"] - oy, SUBTLE, 1.8, 7.0))
    lx, ly, lw, _ = q["lockup"]
    b.append(logo("eoc/logo_elixir_on_cloud_lockup.svg", lx - ox, ly - oy, w=lw)[0])
    for (key, _, _), px in zip(PROGRAMME, deck.where_prog_x()):
        data = base64.b64encode(programme_icon_png(key)).decode()
        sz = g["prog_icon"]
        b.append(f'<image x="{px - ox:.2f}" y="{g["prog_top"] - oy:.2f}" width="{sz}" height="{sz}" '
                 f'preserveAspectRatio="xMidYMid meet" href="data:image/png;base64,{data}"/>')
    save("where-ecp", g["w"], g["h"], "".join(b))


def genxt_fixed(w: float, h: float) -> str:
    """The fixed GENXT SVG (logo folder, build/logos.toml), trimmed to its drawn area."""
    import re
    src = Path(deck.GENXT_FIXED).read_text(encoding="utf-8")
    src = re.sub(r"<\?xml.*?\?>|<!--.*?-->", "", src, flags=re.S)
    src = re.sub(r"<sodipodi:namedview\b.*?(/>|</sodipodi:namedview>)", "", src, flags=re.S)
    body = re.search(r"<svg\b[^>]*>(.*)</svg>", src, flags=re.S).group(1)
    body = body.replace('id="', 'id="genxt-').replace("url(#", "url(#genxt-")
    x0, y0, x1, y1, _, _ = deck.GENXT_INK
    return (f'<svg x="0" y="0" width="{w:.3f}" height="{h:.3f}" viewBox="{x0} {y0} {x1 - x0} {y1 - y0}" '
            f'preserveAspectRatio="xMidYMid meet" fill="none">{body}</svg>')


def lockup_final() -> None:
    _, _, w, _ = deck.final_lockup_geom()
    rel = "eoc/logo_elixir_on_cloud_lockup.svg"
    save("lockup-final", w, w / logo_ratio(rel), logo(rel, 0, 0, w=snap(w))[0])


def ga4gh_slide() -> None:
    """New slide: the GA4GH logo (SVG master) and GA4GH's figure (PNG at 300 dpi of its slide size)."""
    from PIL import Image
    g = L["ga4gh"]
    w = g["logo_w"]
    save("ga4gh-logo", w, w / logo_ratio("partners/ga4gh.svg"), logo("partners/ga4gh.svg", 0, 0, w=snap(w))[0])
    with Image.open(deck.GA4GH_FIGURE) as im:
        fh = g["fig_h"]
        fw = fh * im.size[0] / im.size[1]
        px = (round(fw * deck.DPI / 72), round(fh * deck.DPI / 72))
        im.convert("RGB").resize(px, Image.LANCZOS).save(OUT / "ga4gh-figure.png", optimize=True)
    WRITTEN.append(("ga4gh-figure (PNG only)", fw, fh))


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    lockups()
    lockup_final()
    why()
    why2()
    where()
    ga4gh_slide()
    icons()
    toolkit_chips()
    trust_band()
    ls_login()
    testbed()
    running_map()
    wheel()
    partners()
    funding_logos()
    for name, w, h in WRITTEN:
        print(f"{name}\t{w:.2f} x {h:.2f} pt")


if __name__ == "__main__":
    main()
