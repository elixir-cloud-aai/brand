"""Brand kit primitives for the ELIXIR On-Cloud D4.7 materials.

Palette, type, text measuring and wrapping, logo inlining, icons, the
network pattern and QR codes. All geometry is in millimetres; the SVG
documents use a viewBox in millimetres.
"""

from __future__ import annotations

import base64
import math
import random
import re
from functools import lru_cache
from pathlib import Path

import segno
from fontTools.ttLib import TTFont

import logopaths

# Logos and slide templates: resolved through build/logos.toml (logopaths.py). Our logos are in
# logos/; third-party ones in the logo folder EOC_LOGO_DIR (default ~/Work/shared/logos).
FONT_DIR = Path(__file__).resolve().parents[1] / "fonts"  # Open Sans, static weights (OFL)

# --- Palette (ELIXIR Brand Guidelines 2025 + ELIXIR On-Cloud logo) -------
ROYAL = "#023452"      # headings, dark areas
ROYAL_DEEP = "#012538"  # gradient end on dark areas
GREY = "#4D4848"       # body text
ORANGE = "#F47D20"     # action, highlights (never small text)
TEAL = "#2AABBF"       # federation, Compute category
OLIVE = "#BEBF32"      # sparingly
PAPER = "#FAF9F6"      # light content areas
TINT = "#EEF2F4"       # boxes on paper
LINE = "#D5DDE2"       # hairlines on paper
MUTED = "#8A9BA6"      # captions on paper
ON_DARK_MUTED = "#9FB6C6"  # captions on royal

CATEGORY = {"compute": TEAL, "tools": ORANGE, "trust": ROYAL}

PT = 0.3528  # mm per point

WEIGHTS = {300: "Light", 400: "Regular", 600: "SemiBold", 700: "Bold", 800: "ExtraBold"}


@lru_cache(maxsize=None)
def _font(weight: int, italic: bool = False) -> tuple[dict[int, int], int, dict[str, int]]:
    name = "Italic" if italic and weight == 400 else WEIGHTS[weight]
    tt = TTFont(FONT_DIR / f"OpenSans-{name}.ttf")
    cmap = tt.getBestCmap()
    hmtx = tt["hmtx"].metrics
    return cmap, tt["head"].unitsPerEm, {g: hmtx[g][0] for g in hmtx}


def text_width(text: str, size_pt: float, weight: int = 400, italic: bool = False) -> float:
    """Width of `text` in mm at `size_pt`."""
    cmap, upm, adv = _font(weight, italic)
    units = sum(adv.get(cmap.get(ord(c), ".notdef"), upm // 2) for c in text)
    return units / upm * size_pt * PT


def wrap(text: str, size_pt: float, max_mm: float, weight: int = 400) -> list[str]:
    """Greedy word wrap to `max_mm`."""
    lines: list[str] = []
    cur = ""
    for word in text.split():
        cand = f"{cur} {word}".strip()
        if text_width(cand, size_pt, weight) <= max_mm or not cur:
            cur = cand
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def esc(s: str) -> str:
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def text(x: float, y: float, s: str, size: float, fill: str = GREY, weight: int = 400,
         anchor: str = "start", italic: bool = False, opacity: float = 1.0,
         spacing: float = 0.0, preserve: bool = False) -> str:
    """One line of text; `size` in points, `y` is the baseline. `preserve` keeps runs of spaces."""
    style = "italic" if italic else "normal"
    ls = f' letter-spacing="{spacing:.3f}"' if spacing else ""
    ls += ' xml:space="preserve"' if preserve else ""
    op = f' opacity="{opacity}"' if opacity != 1 else ""
    return (f'<text x="{x:.2f}" y="{y:.2f}" font-family="Open Sans" font-size="{size * PT:.3f}" '
            f'font-weight="{weight}" font-style="{style}" fill="{fill}" text-anchor="{anchor}"{ls}{op}>'
            f"{esc(s)}</text>")


def para(x: float, y: float, s: str, size: float, max_mm: float, fill: str = GREY,
         weight: int = 400, lead: float = 1.35, anchor: str = "start",
         italic: bool = False) -> tuple[str, float]:
    """Wrapped paragraph; returns (svg, y after the last line)."""
    out = []
    for i, line in enumerate(wrap(s, size, max_mm, weight)):
        out.append(text(x, y + i * size * PT * lead, line, size, fill, weight, anchor, italic))
    n = len(out)
    return "".join(out), y + (n - 1) * size * PT * lead


# --- Logos -----------------------------------------------------------------
_counter = [0]


@lru_cache(maxsize=None)
def _logo_src(rel: str) -> tuple[str, float, float, str]:
    """Body, size and viewBox of the SVG logo with the logical key `rel` (build/logos.toml)."""
    src = logopaths.svg(rel).read_text(encoding="utf-8")
    src = re.sub(r"<\?xml.*?\?>", "", src, flags=re.S)
    src = re.sub(r"<!DOCTYPE.*?>", "", src, flags=re.S)
    src = re.sub(r"<!--.*?-->", "", src, flags=re.S)
    # Inkscape page definitions inside a logo become extra PDF pages: drop them.
    src = re.sub(r"<sodipodi:namedview\b[^>]*?/>", "", src, flags=re.S)
    src = re.sub(r"<sodipodi:namedview\b.*?</sodipodi:namedview>", "", src, flags=re.S)
    m = re.search(r"<svg\b([^>]*)>(.*)</svg>", src, flags=re.S)
    attrs, body = m.group(1), m.group(2)
    vb = re.search(r'viewBox="([^"]+)"', attrs)
    if vb:
        x0, y0, w, h = (float(v) for v in re.split(r"[ ,]+", vb.group(1).strip()))
    else:
        w = float(re.search(r'width="([\d.]+)', attrs).group(1))
        h = float(re.search(r'height="([\d.]+)', attrs).group(1))
        x0 = y0 = 0.0
    # Trim to the drawn area measured by build/bbox.sh (fractions of the page).
    if rel in _BBOX:
        pw, ph, bw, bh, bx, by = _BBOX[rel]
        x0, y0, w, h = x0 + bx / pw * w, y0 + by / ph * h, bw / pw * w, bh / ph * h
    return body, w, h, f"{x0} {y0} {w} {h}"


def _load_bbox() -> dict[str, tuple[int, ...]]:
    out: dict[str, tuple[int, ...]] = {}
    f = Path(__file__).with_name("bbox.tsv")
    if f.exists():
        for line in f.read_text().splitlines():
            rel, pw, ph, bb = line.split("\t")
            m = re.match(r"(\d+)x(\d+)\+(\d+)\+(\d+)", bb)
            if m:
                out[rel] = (int(pw), int(ph), *(int(v) for v in m.groups()))
    return out


_BBOX = _load_bbox()


def logo_ratio(rel: str) -> float:
    _, w, h, _ = _logo_src(rel)
    return w / h


def logo(rel: str, x: float, y: float, w: float | None = None, h: float | None = None,
         anchor: str = "start") -> tuple[str, float, float]:
    """Inline an SVG logo, namespacing its ids and classes; returns (svg, w, h)."""
    body, vw, vh, vb = _logo_src(rel)
    ratio = vw / vh
    if w is None:
        w = h * ratio
    if h is None:
        h = w / ratio
    if anchor == "middle":
        x -= w / 2
    elif anchor == "end":
        x -= w
    _counter[0] += 1
    p = f"g{_counter[0]}-"
    body = re.sub(r'\bid="([^"]+)"', lambda m: f'id="{p}{m.group(1)}"', body)
    body = re.sub(r"url\(#([^)]+)\)", lambda m: f"url(#{p}{m.group(1)})", body)
    body = re.sub(r'href="#([^"]+)"', lambda m: f'href="#{p}{m.group(1)}"', body)
    body = re.sub(r"(<style[^>]*>)(.*?)(</style>)",
                  lambda m: m.group(1) + re.sub(r"\.([A-Za-z][\w-]*)(?=[\s,{:.])",
                                                lambda n: f".{p}{n.group(1)}", m.group(2)) + m.group(3),
                  body, flags=re.S)
    body = re.sub(r'class="([^"]+)"',
                  lambda m: 'class="' + " ".join(p + c for c in m.group(1).split()) + '"', body)
    svg = (f'<svg x="{x:.2f}" y="{y:.2f}" width="{w:.2f}" height="{h:.2f}" viewBox="{vb}" '
           f'preserveAspectRatio="xMidYMid meet" overflow="visible">{body}</svg>')
    return svg, w, h


def png(rel: str, x: float, y: float, w: float, h: float) -> str:
    data = base64.b64encode(logopaths.png(rel).read_bytes()).decode()
    return (f'<image x="{x:.2f}" y="{y:.2f}" width="{w:.2f}" height="{h:.2f}" '
            f'preserveAspectRatio="xMidYMid meet" href="data:image/png;base64,{data}"/>')


# --- QR codes ----------------------------------------------------------------
def qr(url: str, x: float, y: float, size: float, fill: str = ROYAL) -> str:
    q = segno.make(url, error="m", micro=False)
    rows = list(q.matrix)
    n = len(rows)
    m = size / n
    d = []
    for r, row in enumerate(rows):
        for c, v in enumerate(row):
            if v:
                d.append(f"M{x + c * m:.3f} {y + r * m:.3f}h{m:.3f}v{m:.3f}h{-m:.3f}z")
    return f'<path d="{"".join(d)}" fill="{fill}"/>'


# --- Network pattern (ELIXIR template motif) --------------------------------
def network(x: float, y: float, w: float, h: float, n: int, seed: int = 7,
            link: float = 0.0, dot: float = 0.0, opacity: float = 0.35) -> str:
    """Dots and lines scattered over a box; `link` = max link length (mm)."""
    rnd = random.Random(seed)
    link = link or max(w, h) / 6
    dot = dot or max(w, h) / 250
    pts = [(x + rnd.random() * w, y + rnd.random() * h) for _ in range(n)]
    lines = []
    for i, (ax, ay) in enumerate(pts):
        near = sorted(((math.hypot(ax - bx, ay - by), j) for j, (bx, by) in enumerate(pts) if j != i))
        for dist, j in near[:2]:
            if dist < link and i < j:
                bx, by = pts[j]
                lines.append(f"M{ax:.2f} {ay:.2f}L{bx:.2f} {by:.2f}")
    dots = []
    for i, (px, py) in enumerate(pts):
        col = ORANGE if i % 5 == 0 else "#5E7F96"
        r = dot * (1.6 if i % 7 == 0 else 1.0)
        dots.append(f'<circle cx="{px:.2f}" cy="{py:.2f}" r="{r:.2f}" fill="{col}"/>')
    return (f'<g opacity="{opacity}"><path d="{"".join(lines)}" stroke="#5E7F96" '
            f'stroke-width="{dot / 3:.3f}" fill="none"/>{"".join(dots)}</g>')


# --- Icons (24-unit grid, round caps, like the EOC logo) --------------------
ICONS: dict[str, str] = {
    # commitments
    "open": '<rect x="5" y="11" width="14" height="10" rx="2"/><path d="M8 11V7a4 4 0 0 1 7.6-1.7"/><circle cx="12" cy="16" r="1.2"/>',
    "standards": '<path d="M9 3v5M15 3v5"/><path d="M6 8h12v3a6 6 0 0 1-12 0z"/><path d="M12 17v4"/>',
    "cloudnative": '<path d="M7 18h10.5a4 4 0 0 0 .6-8 6 6 0 0 0-11.6 1.5A3.3 3.3 0 0 0 7 18z"/><path d="M12 11.5l2 1.2v2.4l-2 1.2-2-1.2v-2.4z"/>',
    "vendor": '<path d="M4 8h13l-3-3M20 16H7l3 3"/>',
    # personas
    "operators": '<rect x="4" y="4" width="16" height="6" rx="1.5"/><rect x="4" y="14" width="16" height="6" rx="1.5"/><path d="M8 7h.01M8 17h.01"/>',
    "developers": '<path d="M8 8l-4 4 4 4M16 8l4 4-4 4M13.5 6l-3 12"/>',
    "researchers": '<path d="M9 3h6M10 3v6l-5 9a2 2 0 0 0 1.8 3h10.4a2 2 0 0 0 1.8-3l-5-9V3"/><path d="M7.5 15h9"/>',
    # toolbox capabilities
    "tasks": '<circle cx="12" cy="12" r="8"/><path d="M10 8.5l5 3.5-5 3.5z"/>',
    "workflows": '<circle cx="5" cy="6" r="2"/><circle cx="19" cy="6" r="2"/><circle cx="12" cy="18" r="2"/><path d="M7 6h10M6 8l5 8.3M18 8l-5 8.3"/>',
    "find": '<circle cx="10.5" cy="10.5" r="6"/><path d="M15 15l5 5"/>',
    "data": '<ellipse cx="12" cy="6" rx="7" ry="2.8"/><path d="M5 6v12c0 1.5 3.1 2.8 7 2.8s7-1.3 7-2.8V6M5 12c0 1.5 3.1 2.8 7 2.8s7-1.3 7-2.8"/>',
    "discover": '<circle cx="12" cy="12" r="8.5"/><path d="M15.5 8.5l-2 5-5 2 2-5z"/>',
    "access": '<path d="M12 3l7 3v5c0 4.5-3 8-7 10-4-2-7-5.5-7-10V6z"/><path d="M9 12l2 2 4-4"/>',
    # trust steps
    "identity": '<rect x="3" y="5" width="18" height="14" rx="2"/><circle cx="9" cy="11" r="2.2"/><path d="M5.8 16a3.4 3.4 0 0 1 6.4 0M14 10h4M14 14h4"/>',
    "permission": '<circle cx="8" cy="12" r="4"/><path d="M12 12h9M18 12v3M21 12v2"/>',
    "chain": '<path d="M10 14a4 4 0 0 0 5.7 0l3-3a4 4 0 0 0-5.7-5.7l-1 1"/><path d="M14 10a4 4 0 0 0-5.7 0l-3 3a4 4 0 0 0 5.7 5.7l1-1"/>',
    # misc
    "agent": '<rect x="5" y="8" width="14" height="11" rx="3"/><path d="M12 4v4M9 13h.01M15 13h.01"/><circle cx="12" cy="3.5" r="1"/>',
    "docs": '<path d="M6 3h9l4 4v14H6z"/><path d="M14 3v5h5M9 12h7M9 16h7"/>',
    "node": '<circle cx="12" cy="12" r="3"/><circle cx="12" cy="12" r="8"/>',
}


def icon(name: str, x: float, y: float, size: float, stroke: str = ROYAL,
         width: float = 1.8) -> str:
    s = size / 24
    return (f'<g transform="translate({x:.2f} {y:.2f}) scale({s:.4f})" fill="none" stroke="{stroke}" '
            f'stroke-width="{width}" stroke-linecap="round" stroke-linejoin="round">{ICONS[name]}</g>')


# --- Integrations strip (light areas only) ----------------------------------
# (parts, caption, optical scale); a part is an SVG logo path or "png:<file>".
INTEGRATIONS = [
    (["tech/nextflow-logo-bg-light.svg"], None, 1.0),
    (["tech/snakemake_big.svg"], None, 1.0),
    (["tech/openwdl-full-cyan-logo-black-text.svg"], None, 1.15),
    (["tech/nvidia-logo.svg"], "FLARE", 1.15),
    (["tech/kubernetes.svg", "tech/kubernetes_name_blue.svg"], None, 1.0),
    (["tech/openshift.svg"], None, 2.9),
    (["png:elsri_logo-wosub.png"], "LS Login", 1.5),
]


def _part_ratio(part: str) -> float:
    if part.startswith("png:"):
        return 896 / 284
    return logo_ratio(part)


def strip(x: float, y: float, w: float, h: float, cap_size: float = 6.0,
          entries: list | None = None) -> str:
    """Logos in one row across width `w`, base height `h`, vertically centred on y + h/2."""
    entries = entries or INTEGRATIONS
    sizes = []
    for parts, cap, k in entries:
        eh = h * k
        ws = []
        for i, part in enumerate(parts):
            ph = eh * (1.6 if (len(parts) > 1 and i == 0) else 1.0)
            ws.append((part, ph, ph * _part_ratio(part)))
        gap = eh * 0.25 if len(parts) > 1 else 0
        sizes.append((ws, cap, eh, sum(p[2] for p in ws) + gap))
    total = sum(s[3] for s in sizes)
    fit = min(1.0, w * 0.82 / total)
    if fit < 1.0:
        sizes = [([(p, ph * fit, pw * fit) for p, ph, pw in ws], cap, eh * fit, ew * fit)
                 for ws, cap, eh, ew in sizes]
        total *= fit
    space = (w - total) / (len(sizes) - 1)
    out = []
    cx = x
    mid = y + h / 2
    for ws, cap, eh, ew in sizes:
        px = cx
        for part, ph, pw in ws:
            top = mid - ph / 2 - (cap_size * PT * 0.7 if cap else 0)
            if part.startswith("png:"):
                out.append(png(part[4:], px, top, pw, ph))
            else:
                out.append(logo(part, px, top, w=pw)[0])
            px += pw + (eh * 0.25)
        if cap:
            out.append(text(cx + ew / 2, mid + eh / 2 + cap_size * PT * 0.6, cap, cap_size,
                            GREY, 600, "middle", spacing=0.25))
        cx += ew + space
    return "".join(out)


def doc(w: float, h: float, body: str, bg: str = PAPER) -> str:
    return (f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" '
            f'xmlns:inkscape="http://www.inkscape.org/namespaces/inkscape" '
            f'xmlns:sodipodi="http://sodipodi.sourceforge.net/DTD/sodipodi-0.dtd" '
            f'xmlns:rdf="http://www.w3.org/1999/02/22-rdf-syntax-ns#" xmlns:cc="http://creativecommons.org/ns#" '
            f'xmlns:dc="http://purl.org/dc/elements/1.1/" xmlns:serif="http://www.serif.com/" '
            f'width="{w}mm" height="{h}mm" viewBox="0 0 {w} {h}">'
            f'<rect width="{w}" height="{h}" fill="{bg}"/>{body}</svg>')


# --- Extra type sets as outlines (12 Dec) ----------------
# Inkscape only sees installed fonts; these families are drawn as paths with
# fontTools so the PDFs need no font install. Files: fonts/ (OFL).
EXTRA_FONTS = {
    "lato": "/usr/share/fonts/truetype/lato/Lato-{w}.ttf",          # web (landing page, docs)
    "merriweather": str(Path(__file__).resolve().parents[1] / "fonts/Merriweather-VF.ttf"),  # secondary, rare
    "mono": "/usr/share/fonts/truetype/noto/NotoSansMono-{w}.ttf",  # code, URLs in technical material
    "caveat": str(Path(__file__).resolve().parents[1] / "fonts/Caveat-VF.ttf"),  # handwritten notes, very rare
    # flyer bubble candidates (round 4): static files, one weight
    "patrickhand": str(Path(__file__).resolve().parents[1] / "fonts/PatrickHand-Regular.ttf"),
    "gochihand": str(Path(__file__).resolve().parents[1] / "fonts/GochiHand-Regular.ttf"),
}
FAMILY_NAMES = {"lato": "Lato", "merriweather": "Merriweather", "mono": "Noto Sans Mono",
                "caveat": "Caveat", "patrickhand": "Patrick Hand", "gochihand": "Gochi Hand"}
_STATIC_W = {300: "Light", 400: "Regular", 600: "Bold", 700: "Bold", 800: "Black"}


@lru_cache(maxsize=None)
def _extra_font(family: str, weight: int = 400, italic: bool = False) -> TTFont:
    spec = EXTRA_FONTS[family]
    if "{w}" in spec:
        w = _STATIC_W.get(weight, "Regular")
        if family == "mono" and w in ("Light", "Black"):
            w = "Regular" if w == "Light" else "Bold"
        if italic and family == "lato":
            w = "Italic" if w == "Regular" else f"{w}Italic"
        return TTFont(spec.format(w=w))
    from fontTools.varLib import instancer
    tt = TTFont(spec)
    if "fvar" not in tt:  # static single-weight file
        return tt
    axes = {a.axisTag: a for a in tt["fvar"].axes}
    loc = {"wght": max(axes["wght"].minValue, min(axes["wght"].maxValue, weight))}
    if "wdth" in axes:
        loc["wdth"] = 100
    if "opsz" in axes:
        loc["opsz"] = max(axes["opsz"].minValue, min(axes["opsz"].maxValue, 18))
    return instancer.instantiateVariableFont(tt, loc)


def path_text(x: float, y: float, s: str, size: float, family: str, fill: str = GREY,
              weight: int = 400, anchor: str = "start", italic: bool = False,
              skew: float = 0.0) -> tuple[str, float]:
    """Text in an extra family drawn as outlines; `size` in pt, `y` baseline. Returns (svg, width mm).

    `skew` (degrees) fakes an oblique where the family has no italic file.
    """
    from fontTools.pens.svgPathPen import SVGPathPen
    from fontTools.pens.transformPen import TransformPen
    tt = _extra_font(family, weight, italic)
    gs = tt.getGlyphSet()
    cmap = tt.getBestCmap()
    upm = tt["head"].unitsPerEm
    k = size * PT / upm
    total = sum(gs[cmap.get(ord(c), ".notdef")].width for c in s) * k
    x0 = x - (total / 2 if anchor == "middle" else total if anchor == "end" else 0)
    pen = SVGPathPen(gs)
    adv = 0.0
    sh = math.tan(math.radians(skew))
    for c in s:
        g = cmap.get(ord(c), ".notdef")
        tp = TransformPen(pen, (k, 0, -sh * k, -k, x0 + adv, y))
        gs[g].draw(tp)
        adv += gs[g].width * k
    return f'<path d="{pen.getCommands()}" fill="{fill}"/>', total


# --- Logomarks (integrations shown as marks only, round 3) --------------------
# rel path, crop of the trimmed drawing as fractions (x, y, w, h) or None. Crops only cut the
# viewBox of the official file; no shape is redrawn. The NVIDIA file is eye + wordmark: the crop
# keeps the eye (measured on build/bbox/tech_nvidia-logo-square.svg.png, rows 0-750 of 1178).
LOGOMARKS = {
    "nextflow": ("tech/nextflow-icon.svg", None),
    "snakemake": ("tech/snakemake.svg", None),
    "wdl": ("tech/openwdl-logo-cyan.svg", None),
    "nvflare": ("tech/nvidia-logo-square.svg", (0.061, 0.0, 0.709, 0.637)),
    "kubernetes": ("tech/kubernetes.svg", None),
    "nebius": ("partners/nebius-symbol.svg", None),
    "openshift": ("tech/openshift.svg", (0.04, 0.0, 0.91, 0.765)),  # mark only, no wordmark
    "ga4gh": ("partners/ga4gh.svg", (0.0, 0.0, 0.221, 0.848)),  # ring only (bbox x 0-352, y 0-352 of 1600 x 416)
}


def logomark(key: str, cx: float, cy: float, box: float) -> str:
    """A logomark centred on (cx, cy), fitted into a square of `box` mm."""
    rel, crop = LOGOMARKS[key]
    body, vw, vh, vb = _logo_src(rel)
    x0, y0, w, h = (float(v) for v in vb.split())
    if crop:
        fx, fy, fw, fh = crop
        x0, y0, w, h = x0 + fx * w, y0 + fy * h, fw * w, fh * h
    k = box / max(w, h)
    dw, dh = w * k, h * k
    _counter[0] += 1
    p = f"m{_counter[0]}-"
    body = re.sub(r'\bid="([^"]+)"', lambda m: f'id="{p}{m.group(1)}"', body)
    body = re.sub(r"url\(#([^)]+)\)", lambda m: f"url(#{p}{m.group(1)})", body)
    body = re.sub(r'href="#([^"]+)"', lambda m: f'href="#{p}{m.group(1)}"', body)
    body = re.sub(r"(<style[^>]*>)(.*?)(</style>)",
                  lambda m: m.group(1) + re.sub(r"\.([A-Za-z][\w-]*)(?=[\s,{:.])",
                                                lambda n: f".{p}{n.group(1)}", m.group(2)) + m.group(3),
                  body, flags=re.S)
    body = re.sub(r'class="([^"]+)"',
                  lambda m: 'class="' + " ".join(p + c for c in m.group(1).split()) + '"', body)
    # Inkscape ignores overflow="hidden" on nested <svg>: clip explicitly to the mark's box.
    cid = f"{p}clip"
    return (f'<clipPath id="{cid}"><rect x="{cx - dw / 2:.3f}" y="{cy - dh / 2:.3f}" width="{dw:.3f}" '
            f'height="{dh:.3f}"/></clipPath><g clip-path="url(#{cid})">'
            f'<svg x="{cx - dw / 2:.3f}" y="{cy - dh / 2:.3f}" width="{dw:.3f}" height="{dh:.3f}" '
            f'viewBox="{x0} {y0} {w} {h}" preserveAspectRatio="xMidYMid meet">'
            f"{body}</svg></g>")
