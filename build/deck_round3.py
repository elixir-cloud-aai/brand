"""Round 3 (review v5, 13 Dec 2026): Slides API batches that apply the review to the live Google deck.

The live deck (docs.google.com/presentation/d/10lzQJc3k9cU4cWYsebr3TKruZQrlt3JnTNgWkfUJk2M) holds
the maintainers' own edits, so round 3 edits it in place instead of re-uploading build/deck.py's .pptx.
Positions come from the layout table of build/deck.py and from build/deck_assets.py, so native
labels line up with the PNG graphics.

    .venv/bin/python build/deck_round3.py text   > batch-text.json    # batch 1: no new images
    .venv/bin/python build/deck_round3.py images urls.json > batch-images.json   # batch 2

urls.json maps asset name -> a Google-fetchable image URL (the contentUrl of that PNG in a
converted scratch copy; no sharing change). Each batch goes out with writeControl.requiredRevisionId
from a fresh read.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import deck  # noqa: E402
import deck_assets as da  # noqa: E402
from deck import L, MUTED, GREY, ROYAL  # noqa: E402

EMU = 12700
FONT = "Open Sans"
INSET = 7.2  # Slides' default text-box inset left/right (pt)


def rgb(hexs: str) -> dict:
    h = hexs.lstrip("#")
    return {"opaqueColor": {"rgbColor": {k: int(h[i:i + 2], 16) / 255 for k, i in
                                         (("red", 0), ("green", 2), ("blue", 4))}}}


def xf(x, y, sx=1.0, sy=1.0) -> dict:
    return {"scaleX": sx, "scaleY": sy, "translateX": x * EMU, "translateY": y * EMU, "unit": "EMU"}


def move(oid, x, y, sx, sy) -> dict:
    return {"updatePageElementTransform": {"objectId": oid, "applyMode": "ABSOLUTE",
                                           "transform": xf(x, y, sx, sy)}}


def box_move(oid, base, x, y, w, h) -> dict:
    """Move/resize a 3000000-EMU-based shape to the given frame (pt)."""
    return move(oid, x, y, w * EMU / base, h * EMU / base)


def text_box(oid, page, x, y, w, h, paras, align="START", valign="TOP", space=0.0) -> list[dict]:
    """New text box; paras = [[(text, size, weight, colour, italic), ...], ...]. x, w are the text
    column; the box is widened by the default inset on both sides."""
    reqs = [{"createShape": {"objectId": oid, "shapeType": "TEXT_BOX", "elementProperties": {
        "pageObjectId": page,
        "size": {"width": {"magnitude": (w + 2 * INSET) * EMU, "unit": "EMU"},
                 "height": {"magnitude": h * EMU, "unit": "EMU"}},
        "transform": xf(x - INSET, y)}}}]
    full, spans, starts = "", [], []
    for i, runs in enumerate(paras):
        if i:
            full += "\n"
        starts.append(len(full))
        for t, size, weight, colour, italic in runs:
            spans.append((len(full), len(full) + len(t), size, weight, colour, italic))
            full += t
    reqs.append({"insertText": {"objectId": oid, "insertionIndex": 0, "text": full}})
    for a, b, size, weight, colour, italic in spans:
        reqs.append({"updateTextStyle": {"objectId": oid, "textRange": {"type": "FIXED_RANGE",
                     "startIndex": a, "endIndex": b}, "style": {
            "fontFamily": FONT, "weightedFontFamily": {"fontFamily": FONT, "weight": weight},
            "bold": weight >= 700, "italic": italic, "fontSize": {"magnitude": size, "unit": "PT"},
            "foregroundColor": rgb(colour)},
            "fields": "fontFamily,weightedFontFamily,bold,italic,fontSize,foregroundColor"}})
    reqs.append({"updateParagraphStyle": {"objectId": oid, "textRange": {"type": "ALL"},
                 "style": {"alignment": align, "lineSpacing": 100, "spaceAbove": {"magnitude": 0, "unit": "PT"},
                           "spaceBelow": {"magnitude": 0, "unit": "PT"}},
                 "fields": "alignment,lineSpacing,spaceAbove,spaceBelow"}})
    if space:
        for s in starts[1:]:
            reqs.append({"updateParagraphStyle": {"objectId": oid, "textRange": {
                "type": "FIXED_RANGE", "startIndex": s, "endIndex": s + 1},
                "style": {"spaceAbove": {"magnitude": space, "unit": "PT"}}, "fields": "spaceAbove"}})
    reqs.append({"updateShapeProperties": {"objectId": oid, "shapeProperties": {"contentAlignment": valign},
                 "fields": "contentAlignment"}})
    return reqs


def replace_keep_style(oid, old_len, new) -> list[dict]:
    """Insert before the old text (inherits its style), then delete the old text."""
    return [{"insertText": {"objectId": oid, "insertionIndex": 0, "text": new}},
            {"deleteText": {"objectId": oid, "textRange": {"type": "FIXED_RANGE", "startIndex": len(new),
                                                             "endIndex": len(new) + old_len}}}]


CONTACT_FOOTER = "cloud-service@elixir-europe.org  ·  elixir-on.cloud"
GA4GH_MISSION = ("GA4GH aims to accelerate progress in human health by establishing a shared global "
                 "approach to responsible, broad, and democratised use of genomic and related health data.")
GA4GH_URL_SHORT = "ga4gh.org/about-us"
NOTES = {
    "p2": "Moving the data to the analysis is blocked by privacy, law and size. So we move the analysis "
          "to the data: the data stays, results come back.",
    "p3": "ELIXIR On-Cloud is a product of the whole ELIXIR Compute Platform: access, data, cloud and "
          "provenance all flow into it. Within ELIXIR it belongs to the Technology tier and the "
          "Federated Service Delivery priority area.",
    "ga4gh": "GA4GH sets the standards for responsible genomic and health data use. As a Driver Project "
             "we pilot them in practice and help guide them, with a vote on the Product Steering Committee.",
    "p13": "Thanks to our partners and funders.",
}


def batch_text() -> list[dict]:
    r: list[dict] = []
    # --- Slide 1: lockup up and smaller; title; layout footer -------------------------------
    g = L["title_lockup"]
    w = g["w"]
    r.append(move("p1_i5", g["right"] - w, g["top"], 121.92 * w / 420.0, 121.92 * w / 420.0))
    t = L["title_text"]
    tw = deck.tw("ELIXIR On-Cloud", t["size"], 700) + 8
    r += text_box("r3_s1_title", "p1", t["right"] - tw, t["top"], tw, t["size"] * deck.LH + 8,
                  [[("ELIXIR On-Cloud", t["size"], 700, ROYAL, False)]], align="END")
    fw = deck.tw(CONTACT_FOOTER, 24, 400, True) + 30
    r += replace_keep_style("p16_i15", len("elixir-europe.org"), CONTACT_FOOTER)
    r.append(box_move("p16_i15", 3e6, 921.2 - fw, 491.13, fw, 34.25))
    r.append({"updateParagraphStyle": {"objectId": "p16_i15", "textRange": {"type": "ALL"},
                                       "style": {"alignment": "END"}, "fields": "alignment"}})
    # --- Slide 14 (final layout): footer text; ELIXIR logo and social block go -------------
    r += replace_keep_style("p20_i50", len("elixir-europe.org"), CONTACT_FOOTER)
    r.append(box_move("p20_i50", 3e6, 940.0 - fw, 485.92, fw, 34.25))
    r.append({"updateParagraphStyle": {"objectId": "p20_i50", "textRange": {"type": "ALL"},
                                       "style": {"alignment": "END"}, "fields": "alignment"}})
    for oid in ("p20_i52", "p20_i53", "p20_i56", "p20_i59", "p14_i3", "p14_i4"):
        r.append({"deleteObject": {"objectId": oid}})
    # --- Slide 7: no LS Login button; band and card shorter, content re-centred -------------
    r.append({"deleteObject": {"objectId": "p7_i15"}})
    tg = deck.trust_geom()
    dy = tg["cy"] - 269.0  # old band centre 174 + 95
    card_h = L["trust"]["band_bot"] + deck.CARD_P - deck.CARD[1]
    r.append(box_move("p7_i4", 3e6, 56.0, 146.0, 848.0, card_h))
    return r, dy, card_h


def shift_y(read: dict, page: str, ids: list[str], dy: float) -> list[dict]:
    out = []
    els = {e["objectId"]: e for s in read["slides"] if s["objectId"] == page for e in s["pageElements"]}
    for oid in ids:
        t = els[oid]["transform"]
        out.append(move(oid, t.get("translateX", 0) / EMU, t.get("translateY", 0) / EMU + dy,
                        t.get("scaleX", 1), t.get("scaleY", 1)))
    return out


def batch_text_full(read: dict) -> list[dict]:
    r, dy, _ = batch_text()
    r += shift_y(read, "p7", [f"p7_i{i}" for i in range(6, 15)], dy)
    # --- Slide 13: three rows, larger CSC / Athena RC / IIAP; footer at the bottom ----------
    ga = L["ack"]
    cx, cy, cw, ch = ga["card"]
    r.append(box_move("p13_i3", 3e6, cx, cy, cw, ch))
    els = {e["objectId"]: e for s in read["slides"] if s["objectId"] == "p13" for e in s["pageElements"]}
    ids = [f"p13_i{i}" for i in range(4, 14)]
    for oid, (name, x, y, w, h) in zip(ids, deck.ack_positions()):
        if name == "ack-genxt":
            continue  # replaced by the fixed logo in the images batch
        base = els[oid]["size"]["width"]["magnitude"]
        s = w * EMU / base
        r.append(move(oid, x, y, s, s))
    fy = ga["footer_cy"]
    r.append(move("p13_i14", 56.0, fy - 40.08 / 2, 121.92, 121.92))
    t = els["p13_i15"]["transform"]
    r.append(move("p13_i15", t["translateX"] / EMU, fy - 47.0 / 2, t["scaleX"], t["scaleY"]))
    # --- Slide 2: labels under the new graphic (graphic in the images batch) ---------------
    g2 = L["why2"]
    for i, (head, cap) in enumerate((("Moving the data", "not allowed, or too slow"),
                                     ("Moving the analysis", "data stays, results return"))):
        cxh = g2["x"] + g2["w"] * (0.25 + 0.5 * i)
        r += text_box(f"r3_s2_lab{i}", "p2", cxh - 190, g2["head_top"], 380, 50,
                      [[(head, g2["head"], 700, ROYAL, False)], [(cap, g2["cap"], 400, GREY, False)]],
                      align="CENTER", space=g2["cap_gap"])
    # --- Slide 3: old ELIXIR slide goes; native labels for the new graphic -----------------
    for oid in ("p3_i920", "p3_i921", "p3_i922"):
        r.append({"deleteObject": {"objectId": oid}})
    gw, q = L["where"], da.where_geom()
    r += text_box("r3_s3_ecp", "p3", gw["ecp_cx"] - gw["ecp_label_w"] / 2, q["ecp_label_top"],
                  gw["ecp_label_w"], 2 * gw["ecp_label"] * deck.LH + 6,
                  [[("ELIXIR Compute Platform", gw["ecp_label"], 700, ROYAL, False)]], align="CENTER")
    for i, ((num, theme, _), ry) in enumerate(zip(da.WP_THEMES, gw["rows"])):
        r += text_box(f"r3_s3_wp{i}", "p3", q["text_x"], ry - 20, q["text_r"] - q["text_x"] + 10, 40,
                      [[(num + " ", gw["wp_num"], 600, MUTED, False), (theme, gw["wp_theme"], 700, ROYAL, False)]],
                      valign="MIDDLE")
    for i, ((_, kind, name), px) in enumerate(zip(da.PROGRAMME, deck.where_prog_x())):
        lx = px + gw["prog_icon"] + gw["prog_gap"]
        r += text_box(f"r3_s3_prog{i}", "p3", lx, gw["prog_top"] - 4, 300, gw["prog_icon"] + 8,
                      [[(kind, gw["prog_kind"], 400, MUTED, False)], [(name, gw["prog_name"], 700, ROYAL, False)]],
                      valign="MIDDLE")
    # --- New slide after 3: GA4GH Driver Project (copy of slide 2 for its title placeholder) --
    r.append({"duplicateObject": {"objectId": "p2", "objectIds": {
        "p2": "r3_s_ga4gh", "p2_i2": "r3_g_title", "p2_i3": "r3_g_sub", "p2_i4": "r3_g_img",
        "r3_s2_lab0": "r3_g_x0", "r3_s2_lab1": "r3_g_x1"}}})
    for oid in ("r3_g_sub", "r3_g_img", "r3_g_x0", "r3_g_x1"):
        r.append({"deleteObject": {"objectId": oid}})
    r += [{"deleteText": {"objectId": "r3_g_title", "textRange": {"type": "ALL"}}},
          {"insertText": {"objectId": "r3_g_title", "insertionIndex": 0, "text": "GA4GH Driver Project"}}]
    r.append({"updateSlidesPosition": {"slideObjectIds": ["r3_s_ga4gh"], "insertionIndex": 4}})  # index counted before the move: lands after slide 3
    gg = L["ga4gh"]
    fig_w = gg["fig_h"] * 5588 / 4320
    r += text_box("r3_g_credit", "r3_s_ga4gh", gg["fig_x"], gg["fig_y"] + gg["fig_h"] + 2, fig_w, 18,
                  [[("Image: GA4GH", gg["credit"], 400, MUTED, False)]])
    r += text_box("r3_g_quote", "r3_s_ga4gh", gg["col_x"], gg["quote_top"], gg["col_w"], 130,
                  [[("“" + GA4GH_MISSION + "”", gg["quote"], 400, GREY, True)],
                   [(GA4GH_URL_SHORT, 12, 400, MUTED, False)]], space=6)
    r += text_box("r3_g_points", "r3_s_ga4gh", gg["col_x"], gg["points_top"], gg["col_w"], 100,
                  [[("As a ", gg["points"], 400, GREY, False), ("Driver Project", gg["points"], 700, ROYAL, False),
                    (", ELIXIR On-Cloud pilots GA4GH standards and helps guide them.", gg["points"], 400, GREY, False)],
                   [("A ", gg["points"], 400, GREY, False), ("voting seat", gg["points"], 700, ROYAL, False),
                    (" on the GA4GH Product Steering Committee.", gg["points"], 400, GREY, False)]], space=10)
    # --- Speaker notes -------------------------------------------------------------------
    for page in ("p2", "p3", "p13"):
        nid = f"{page}:notes_i3"
        r += [{"deleteText": {"objectId": nid, "textRange": {"type": "ALL"}}},
              {"insertText": {"objectId": nid, "insertionIndex": 0, "text": NOTES[page]}}]
    return r


def batch_images(urls: dict, ga4gh_notes_id: str | None) -> list[dict]:
    r: list[dict] = []

    def img(oid, name, page, x, y, w, h):
        return {"createImage": {"objectId": oid, "url": urls[name], "elementProperties": {
            "pageObjectId": page, "size": {"width": {"magnitude": w * EMU, "unit": "EMU"},
                                           "height": {"magnitude": h * EMU, "unit": "EMU"}},
            "transform": xf(x, y)}}}
    sizes = {n: (w, h) for n, w, h in da.WRITTEN}
    g2 = L["why2"]
    r.append({"deleteObject": {"objectId": "p2_i4"}})
    r.append(img("r3_s2_graphic", "why-problem-solution", "p2", g2["x"], g2["y"], *sizes["why-problem-solution"]))
    gw = L["where"]
    r.append(img("r3_s3_graphic", "where-ecp", "p3", gw["x"], gw["y"], *sizes["where-ecp"]))
    gg = L["ga4gh"]
    fig_w = gg["fig_h"] * 5588 / 4320
    r.append(img("r3_g_figure", "ga4gh-figure", "r3_s_ga4gh", gg["fig_x"], gg["fig_y"], fig_w, gg["fig_h"]))
    r.append(img("r3_g_logo", "ga4gh-logo", "r3_s_ga4gh", gg["col_x"], gg["logo_y"], *sizes["ga4gh-logo"]))
    # final slide: lockup with its ELIXIR part where the template's ELIXIR logo was
    x, y, _, _ = deck.final_lockup_geom()
    lw, lh = sizes["lockup-final"]
    y_asset = y - (221 - 216.9) * (200.312 / (3093 - 788))  # asset is trimmed to bbox.tsv (43/450 of the page)
    r.append(img("r3_s14_lockup", "lockup-final", "p14", x, y_asset, lw, lh))
    tg = deck.trust_geom()
    r.append({"deleteObject": {"objectId": "p7_i5"}})
    r.append(img("r3_s7_band", "trust-band", "p7", tg["bx"], tg["top"], *sizes["trust-band"]))
    # z-order: the band right above the card (below icons and labels)
    r.append({"updatePageElementsZOrder": {"pageElementObjectIds": ["r3_s7_band"], "operation": "SEND_TO_BACK"}})
    r.append({"updatePageElementsZOrder": {"pageElementObjectIds": ["p7_i4"], "operation": "SEND_TO_BACK"}})
    pos = {n: (x, y, w, h) for n, x, y, w, h in deck.ack_positions()}
    r.append({"deleteObject": {"objectId": "p13_i12"}})
    r.append(img("r3_s13_genxt", "ack-genxt", "p13", *pos["ack-genxt"]))
    if ga4gh_notes_id:
        r += [{"deleteText": {"objectId": ga4gh_notes_id, "textRange": {"type": "ALL"}}},
              {"insertText": {"objectId": ga4gh_notes_id, "insertionIndex": 0, "text": NOTES["ga4gh"]}}]
    return r


if __name__ == "__main__":
    da.main.__globals__["WRITTEN"].clear()
    import contextlib
    import io
    with contextlib.redirect_stdout(io.StringIO()):
        da.main()  # fills WRITTEN (asset sizes); rewrites the SVG masters identically
    mode = sys.argv[1]
    if mode == "text":
        read = json.load(open(sys.argv[2]))
        read = read.get("content", read)
        print(json.dumps(batch_text_full(read)))
    elif mode == "images":
        urls = json.load(open(sys.argv[2]))
        print(json.dumps(batch_images(urls, sys.argv[3] if len(sys.argv) > 3 else None)))
