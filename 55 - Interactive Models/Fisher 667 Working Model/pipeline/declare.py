# -*- coding: utf-8 -*-
"""Stage 7 — the declared-geometry finish, carrying the 657's grammar.

    python pipeline/declare.py

Franz, 2026-10-18: use what the 657 final product learned — the spring,
spring seat, diaphragm, stem connector, indicator disk and scale, maybe
the yoke — "but also be accurate to the 667 model".

That is the right split and this file is built on it:

    THE 657'S GRAMMAR TRANSFERS.  ITS DIMENSIONS DO NOT.

A grammar is how a drawing problem was solved — "a nameplate interrupting
a sectioned wall is front-view detail, so straighten the wall and put the
plate back as a button". That is a statement about engineering drawings
and it holds for any actuator. A dimension is a measurement of the 657
and says nothing about the 667. Every number below is measured from the
667's own masks; every rule below is the 657's, named where it came from.

THE GRAMMARS CARRIED OVER

1. NAMEPLATE OVER A SECTIONED WALL. The 657's `refine2.py` strips the
   front-view housing panel and nameplate surround out of the yoke mask,
   symmetrises from the clean side, and the build draws the nameplate as
   its own element. Measured on the 667: the yoke's left wall sits at a
   steady x through the housing, and across the 142 rows where the
   nameplate sits it jumps inward by 222 px — the same cutout. The wall
   is repaired by interpolating the real wall either side of the
   interruption; nothing is invented, because the wall exists above and
   below and only the span between is missing.

2. SPRING AS PARAMETRIC HALF-TURNS. The 657 draws the coil as alternating
   front and back half-turn strokes between an axis and +-HALFW, never as
   a traced outline, so it can compress under load. Its four parameters
   are all measurable, and are measured here from the 667's coil.

3. DIAPHRAGM AS A MEASURED CENTRELINE. "HARD GEOMETRY: the measured
   centerline is rendered VERBATIM at rest and warped piecewise under
   stroke — never re-approximated." Carried over exactly; the 667's own
   283-point centreline comes from stage 6.

4. HARDWARE KEEPS ITS PAINTED OUTLINE. Spring seat, adjuster, stem
   connector, indicator disk and scale are traced, not parameterised —
   the 657 calls these "EXACT painted geometry (hard geometry)".

WHAT IS NOT CARRIED OVER: every per-part correction in `refine2.py` with
Franz's name against it. Those were decisions about the 657 at its own
gate. The 667's equivalents are his to make, and this file reports what
it measured so he can make them.
"""
from __future__ import annotations

import json
import os
import sys

import cv2
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
PARTS = os.path.join(HERE, "parts")
REFINED = os.path.join(HERE, "refined-parts.json")

KEY = {"yoke": 73, "spring": 18, "nameplate": 39, "stem": 144,
       "diaphragm": 3, "seat": 19, "adjuster": 74, "connector": 31,
       "scale": 32, "disk": 34, "upper": 1, "lower": 64, "plate": 4}


def load(key):
    for f in os.listdir(PARTS):
        if f.startswith("%03d-" % key):
            return cv2.imread(os.path.join(PARTS, f),
                              cv2.IMREAD_GRAYSCALE) > 0
    return None


def main_component(mask):
    n, lab, st, _ = cv2.connectedComponentsWithStats(
        mask.astype(np.uint8), 8)
    if n < 2:
        return mask
    i = 1 + int(np.argmax(st[1:, cv2.CC_STAT_AREA]))
    return lab == i


def wall_gap(mask, out_x=500, pad=80):
    """Find where the part's left wall is missing, and what it should be.

    FINDING THE GAP, NOT ASSUMING IT. The first attempt took the gap to
    be the nameplate's own rows and measured the wall either side of
    those, which returned x 662 above and 370 below -- two different
    things, because 662 is the INNER edge of the recess the nameplate
    sits in, not the wall. The recess is taller than the plate, so the
    rows just above the plate are still inside it.

    So the gap is found from the drawing: the rows where the first ink on
    the row is far from where the wall runs. Measured on the 667 that is
    y 653-834, 182 rows, with the wall at x 368.0 above and 370.0 below
    -- a straight wall either side, which is what makes the repair a
    straight line and not an invention.
    """
    # ALL PIECES, NOT THE LARGEST. The recess being repaired is itself
    # what splits the wall off: the 667's yoke mask is in three pieces,
    # and the 12,116 px upper-left wall (y 444-653) is a separate
    # component from the 93,862 px body. Taking only the largest threw
    # away the very wall this function has to measure, and the repair
    # came back empty.
    body = mask
    first = {}
    for y in range(body.shape[0]):
        r = np.nonzero(body[y])[0]
        if len(r):
            first[y] = int(r[0])
    inside = [y for y, x in first.items() if x > out_x]
    if not inside:
        return None
    runs = []
    s0 = p0 = inside[0]
    for y in inside[1:]:
        if y > p0 + 3:
            runs.append((s0, p0))
            s0 = y
        p0 = y
    runs.append((s0, p0))
    y0, y1 = max(runs, key=lambda r: r[1] - r[0])

    def clean(rows):
        v = [first[y] for y in rows if y in first and first[y] <= out_x]
        return float(np.median(v)) if v else None

    xa = clean(range(y0 - pad, y0))
    xb = clean(range(y1 + 1, y1 + 1 + pad))
    if xa is None or xb is None:
        return None

    # wall thickness, from the same clean rows
    th = []
    for y in list(range(y0 - pad, y0)) + list(range(y1 + 1, y1 + 1 + pad)):
        if y not in first or first[y] > out_x:
            continue
        r = np.nonzero(body[y])[0]
        a = r[0]
        b = a
        for v in r:
            if v <= b + 2:
                b = v
            else:
                break
        th.append(b - a + 1)
    return {"yFrom": int(y0), "yTo": int(y1), "rows": int(y1 - y0 + 1),
            "xAbove": round(xa, 1), "xBelow": round(xb, 1),
            "thickness": round(float(np.median(th)), 1) if th else None}


def spring_params(mask, stem_axis):
    """GRAMMAR 2: axis, half-span, wire diameter, half-turn count."""
    ys, xs = np.nonzero(mask)
    x0, x1 = int(xs.min()), int(xs.max())
    n, _, st, _ = cv2.connectedComponentsWithStats(mask.astype(np.uint8), 8)
    nhalf = sum(1 for i in range(1, n)
                if st[i, cv2.CC_STAT_AREA] > 300)
    # wire diameter from the narrow dimension of the strands: the 25th
    # percentile of horizontal runs, since a run crossing a strand
    # diagonally is longer than the wire is thick.
    runs = []
    for y in range(int(ys.min()) + 40, int(ys.max()) - 40):
        row = mask[y]
        c = 0
        for v in row:
            if v:
                c += 1
            elif c:
                runs.append(c)
                c = 0
        if c:
            runs.append(c)
    wire = float(np.percentile(runs, 25)) if runs else 0.0
    return {"axisX": round(float(stem_axis), 1),
            "x": [x0, x1], "y": [int(ys.min()), int(ys.max())],
            "halfSpan": round((x1 - x0) / 2.0, 1),
            "wire": round(wire, 1), "nHalf": int(nhalf),
            "turns": round(nhalf / 2.0, 1),
            "freeLengthPx": int(ys.max() - ys.min())}


def main():
    ref = json.load(open(REFINED, encoding="utf-8"))
    W, H = ref["frame"]
    mech = ref["mechanism"]
    axis = mech.get("stemAxisX", ref["centrelineX"])

    out = {"frame": [W, H],
           "axisX": axis,
           "note": "axisX is the measured stem axis, not the bounding-box "
                   "centreline (they differ by %.1f px); a model whose stem "
                   "travels should use the stem's own axis."
                   % abs(axis - ref["centrelineX"]),
           "source": ref["source"],
           "grammarFrom": "Fisher 657 Working Model (refine2.py, "
                          "build_refined2.py)",
           "declared": {}}

    # ---- grammar 1: the nameplate cutout in the yoke wall ----
    yk, npl = load(KEY["yoke"]), load(KEY["nameplate"])
    if yk is not None and npl is not None:
        ys, xs = np.nonzero(npl)
        y0, y1 = int(ys.min()), int(ys.max())
        rep = wall_gap(yk)
        if rep:
            rep["rule"] = ("657 grammar: a nameplate recess drawn in front "
                           "view interrupts a sectioned wall. Straighten "
                           "the wall through the gap and put the plate back "
                           "as a button on it.")
        out["declared"]["yokeWallRepair"] = rep
        out["declared"]["nameplateButton"] = {
            "x": [int(xs.min()), int(xs.max())],
            "y": [y0, y1],
            "w": int(xs.max() - xs.min()), "h": int(y1 - y0),
            "note": "drawn as a plate on the wall, not a cut through it"}

    # ---- grammar 2: the spring, parametric ----
    sp = load(KEY["spring"])
    if sp is not None:
        out["declared"]["spring"] = spring_params(sp, axis)

    # ---- grammar 3: the diaphragm, verbatim ----
    if mech.get("diaphragm"):
        d = dict(mech["diaphragm"])
        d["rule"] = ("rendered verbatim at rest, warped piecewise under "
                     "stroke, never re-approximated (657 grammar)")
        out["declared"]["diaphragm"] = d

    # ---- grammar 4: hardware keeps its painted outline ----
    hard = []
    for nm in ("seat", "adjuster", "connector", "scale", "disk"):
        k = KEY[nm]
        p = next((q for q in ref["parts"] if q["key"] == k), None)
        if p:
            hard.append({"key": k, "name": p["name"], "bbox": p["bbox"],
                         "px": p["px"]})
    out["declared"]["exactPaintedGeometry"] = hard

    # ---- what the gate still has to decide ----
    out["openForSignOff"] = [
        "px-per-inch is not calibrated: every number here is master-frame "
        "pixels. One sourced 667 dimension fixes it.",
        "the stem axis (%.1f) and the bounding-box centreline (%.1f) "
        "differ by %.1f px." % (axis, ref["centrelineX"],
                                abs(axis - ref["centrelineX"])),
        "symmetry is measured, never imposed; the asymmetry figure per "
        "part is in refined-parts.json.",
    ]

    with open(os.path.join(HERE, "declared.json"), "w",
              encoding="utf-8", newline="\n") as fh:
        json.dump(out, fh, indent=1)

    d = out["declared"]
    print("  axis x = %.1f (stem's own)" % axis)
    if d.get("yokeWallRepair"):
        r = d["yokeWallRepair"]
        print("  yoke wall repair: y %d..%d (%d rows), wall x %.1f above "
              "-> %.1f below, thickness %.1f"
              % (r["yFrom"], r["yTo"], r["rows"], r["xAbove"], r["xBelow"],
                 r["thickness"]))
        b = d["nameplateButton"]
        print("  nameplate button: %dx%d at (%d,%d)"
              % (b["w"], b["h"], b["x"][0], b["y"][0]))
    if d.get("spring"):
        s = d["spring"]
        print("  spring: axis %.1f, half-span %.1f, wire %.1f, "
              "%d half-turns (~%.1f turns), free length %d px"
              % (s["axisX"], s["halfSpan"], s["wire"], s["nHalf"],
                 s["turns"], s["freeLengthPx"]))
    if d.get("diaphragm"):
        print("  diaphragm: %d centreline points, thickness %s px"
              % (len(d["diaphragm"]["centreline"]),
                 d["diaphragm"]["medianThickness"]))
    print("  exact painted geometry: %s"
          % ", ".join(h["name"] for h in d["exactPaintedGeometry"]))
    print("  wrote declared.json")
    return 0


if __name__ == "__main__":
    sys.exit(main())
