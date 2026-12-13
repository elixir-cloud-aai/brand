"""Europe map from Natural Earth (public domain), Lambert azimuthal equal-area."""

from __future__ import annotations

import json
import math
from pathlib import Path

DATA = Path(__file__).resolve().parents[1] / "data" / "ne_50m_admin_0_countries.geojson"

LAT0, LON0 = math.radians(52.0), math.radians(15.0)


def laea(lon: float, lat: float) -> tuple[float, float]:
    lam, phi = math.radians(lon), math.radians(lat)
    k = math.sqrt(2 / (1 + math.sin(LAT0) * math.sin(phi)
                       + math.cos(LAT0) * math.cos(phi) * math.cos(lam - LON0)))
    x = k * math.cos(phi) * math.sin(lam - LON0)
    y = k * (math.cos(LAT0) * math.sin(phi) - math.sin(LAT0) * math.cos(phi) * math.cos(lam - LON0))
    return x, -y


class Map:
    """Projects lon/lat into a box (x, y, w, h) in mm, framing `extent`."""

    def __init__(self, x: float, y: float, w: float, h: float,
                 extent: tuple[float, float, float, float] = (-10.5, 35.0, 33.5, 70.5)) -> None:
        lon0, lat0, lon1, lat1 = extent
        pts = [laea(lo, la) for lo in (lon0, (lon0 + lon1) / 2, lon1) for la in (lat0, lat1)]
        xs, ys = [p[0] for p in pts], [p[1] for p in pts]
        self.mx, self.my = min(xs), min(ys)
        sx = w / (max(xs) - self.mx)
        sy = h / (max(ys) - self.my)
        self.s = min(sx, sy)
        self.ox = x + (w - (max(xs) - self.mx) * self.s) / 2
        self.oy = y + (h - (max(ys) - self.my) * self.s) / 2
        self.box = (x, y, w, h)

    def xy(self, lon: float, lat: float) -> tuple[float, float]:
        px, py = laea(lon, lat)
        return self.ox + (px - self.mx) * self.s, self.oy + (py - self.my) * self.s

    def countries(self, style: dict[str, tuple[str, str]], default: tuple[str, str],
                  stroke_w: float, min_step: float = 0.6) -> str:
        feats = json.loads(DATA.read_text())["features"]
        out = []
        x, y, w, h = self.box
        for f in feats:
            iso = f["properties"].get("ISO_A2_EH") or f["properties"].get("ISO_A2")
            fill, stroke = style.get(iso, default)
            geom = f["geometry"]
            polys = geom["coordinates"] if geom["type"] == "MultiPolygon" else [geom["coordinates"]]
            d = []
            for poly in polys:
                for ring in poly:
                    lons = [p[0] for p in ring]
                    lats = [p[1] for p in ring]
                    if max(lons) < -30 or min(lons) > 60 or max(lats) < 25 or min(lats) > 75:
                        continue
                    seg = []
                    last = None
                    for lo, la in ring:
                        px, py = self.xy(lo, la)
                        if last and math.hypot(px - last[0], py - last[1]) < min_step:
                            continue
                        seg.append(f"{px:.1f} {py:.1f}")
                        last = (px, py)
                    if len(seg) > 2:
                        d.append("M" + "L".join(seg) + "Z")
            if d:
                out.append(f'<path d="{"".join(d)}" fill="{fill}" stroke="{stroke}" '
                           f'stroke-width="{stroke_w}" stroke-linejoin="round"/>')
        clip = f'<clipPath id="mapclip"><rect x="{x}" y="{y}" width="{w}" height="{h}" rx="12"/></clipPath>'
        return f'<defs>{clip}</defs><g clip-path="url(#mapclip)">{"".join(out)}</g>'
