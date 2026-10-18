# -*- coding: utf-8 -*-
"""Stage 6 — trace and measure the 667 part masks.

    python pipeline/refine.py

Turns `pipeline/parts/*.png` into traced outlines in the master frame,
plus the measurements the model build will need. Output:
`pipeline/refined-parts.json` and `pipeline/refined-preview.svg`.

WHAT THIS STAGE DOES NOT DO, ON PURPOSE.

The 657's `refine2.py` symmetrises castings about the centreline, strips
a front-view panel out of the yoke, forces the housing top flush, and
suppresses corner rounding. Every one of those is a decision Franz made
about that model, per part, at the sign-off gate — they are in the file
as bare assignments with his name in the comment.

None of them is carried over. A correction that was right for the 657 is
not evidence about the 667, and applying it here would be inventing
geometry and calling it tracing. So this stage measures and reports; the
corrections belong at stage 7 where a person makes them.

In particular SYMMETRY IS MEASURED, NOT IMPOSED. Each part gets an
asymmetry figure about the measured centreline. A casting that should be
symmetric and is not tells you the trace needs attention — which is the
information the gate needs, and it is destroyed by symmetrising first.

ORTHO-SNAP IS APPLIED, because it is not an opinion: a segment within a
few degrees of vertical in a sectioned engineering drawing IS vertical,
and the departure is rasterisation. Same tolerance as the 657 uses.
"""
from __future__ import annotations

import json
import math
import os
import sys

import cv2
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
MODEL = os.path.dirname(HERE)
PARTS = os.path.join(HERE, "parts")
INDEX = os.path.join(HERE, "parts-index.json")

# 0.8, not 2.5. Franz, 2026-10-18: "The left armpit is wrong."
# At 2.5 the yoke's left shoulder fillet collapsed to ONE CHORD --
# (393,513) to (383,527) -- which rasterises within 2 px of the arc, so
# every area check passed, but DRAWS as a straight chamfer. The right
# fillet happened to keep two segments and stayed a curve, which is why
# the two armpits looked like different castings.
#
# A tolerance that is invisible to a rasterised comparison is not
# invisible on screen. 0.8 keeps 12 points on each fillet instead of
# 4 and 5, and the whole yoke path goes from 78 points to 230.
EPS = 0.8          # contour simplification, px
SNAP_MAX = 150     # px: longer runs keep their real slope
ANG_TOL = 6.0      # degrees within which a segment is called ortho
MIN_AREA = 150     # px, a contour below this is noise
SEG_MIN = 6.0      # px, segments shorter than this are not snapped


def snap_ortho(pts, tol=ANG_TOL, ref=None):
    """Near-vertical and near-horizontal runs become exactly so.

    SNAPPED TO WHERE THE PAINT IS, not to the midpoint of the run.

    Franz, 2026-10-18: "Why is the inner curve wrong on the left yoke
    anyways? The paint is exact." It is -- this moved it. The yoke's
    left wall tapers from x 368 at the top to 370 at the bottom, which
    is 0.19 degrees and so well inside any tolerance; snapping both
    endpoints to their average put the line at 369 and shifted the
    whole wall. Measured through the stages: painted 367-368,
    findContours 362-368, approxPolyDP 367, snap_ortho 369.

    Done per wall, that turned the painting's +4 px left-right
    difference at the shoulder into -2 -- which is the asymmetric
    "armpit" that kept being chased in the yoke itself.

    With `ref` (the contour the run came from) the snapped line takes
    the MEDIAN of the real boundary points along it, so the wall ends
    up where it was painted. Without it the old midpoint is used, so
    every existing caller behaves exactly as before.
    """
    def _median_along(a, b, axis):
        if ref is None or not len(ref):
            return None
        lo, hi = (min(a[1 - axis], b[1 - axis]),
                  max(a[1 - axis], b[1 - axis]))
        sel = ref[(ref[:, 1 - axis] >= lo - 1) & (ref[:, 1 - axis] <= hi + 1)]
        if len(sel) < 3:
            return None
        mid = (a[axis] + b[axis]) / 2.0
        sel = sel[np.abs(sel[:, axis] - mid) <= 6]
        return float(np.median(sel[:, axis])) if len(sel) >= 3 else None

    pts = [list(p) for p in pts]
    n = len(pts)
    for i in range(n):
        x0, y0 = pts[i]
        x1, y1 = pts[(i + 1) % n]
        dx, dy = x1 - x0, y1 - y0
        seg = (dx * dx + dy * dy) ** 0.5
        if seg < SEG_MIN:
            continue
        # DO NOT FLATTEN A LONG RUN. Over a short edge, snapping to
        # vertical is a rounding; over a 600-row wall it is a decision,
        # and it erased a real taper. The yoke's left wall runs x 383
        # inner at the top and drifts 2 px down the drawing -- 0.19
        # degrees, inside any tolerance -- so the whole wall was
        # collapsed onto one x and moved. The SOURCE has the left inner
        # face at 383 and the right at 661: a genuine 4 px difference
        # that the painting reproduces exactly and this stage removed.
        if seg > SNAP_MAX:
            continue
        a = abs(math.degrees(math.atan2(dy, dx))) % 180
        if a < tol or a > 180 - tol:
            ym = _median_along(pts[i], pts[(i + 1) % n], 1)
            if ym is None:
                ym = (y0 + y1) / 2.0
            pts[i][1] = ym
            pts[(i + 1) % n][1] = ym
        elif abs(a - 90) < tol:
            xm = _median_along(pts[i], pts[(i + 1) % n], 0)
            if xm is None:
                xm = (x0 + x1) / 2.0
            pts[i][0] = xm
            pts[(i + 1) % n][0] = xm
    return [tuple(p) for p in pts]


def trace(mask, eps=EPS, min_area=MIN_AREA):
    """Outer and inner contours, simplified and ortho-snapped.

    A FLOOR THAT DROPS A WHOLE PART IS A BUG, NOT A FILTER. At 150 px the
    two O-rings and the gasket traced to nothing: each is a real keyed
    part of 180-234 px whose contour area falls under the floor. When a
    mask survives stage 5 it has already been judged a part, so the floor
    here only suppresses specks WITHIN it -- and gives way entirely
    rather than erase it.
    """
    cnts, hier = cv2.findContours(mask, cv2.RETR_CCOMP,
                                  cv2.CHAIN_APPROX_SIMPLE)
    keep = [c for c in cnts if abs(cv2.contourArea(c)) >= min_area]
    if not keep and cnts:
        biggest = max(abs(cv2.contourArea(c)) for c in cnts)
        keep = [c for c in cnts if abs(cv2.contourArea(c)) >= biggest * 0.5]
    rings = []
    for c in keep:
        ap = cv2.approxPolyDP(c, eps, True).reshape(-1, 2).astype(float)
        if len(ap) < 3:
            ap = c.reshape(-1, 2).astype(float)
        if len(ap) < 3:
            continue
        rings.append(snap_ortho([tuple(p) for p in ap],
                                ref=c.reshape(-1, 2).astype(float)))
    rings.sort(key=lambda r: -abs(cv2.contourArea(
        np.array(r, np.float32).reshape(-1, 1, 2))))
    return rings


def path_d(rings):
    out = []
    for r in rings:
        out.append("M " + " L ".join("%.1f,%.1f" % (x, y) for x, y in r) + " Z")
    return " ".join(out)


def asymmetry(mask, cx):
    """How far the part departs from mirror symmetry about cx, 0 = perfect.

    Reported, never corrected. A casting that should be symmetric and is
    not is telling you something about the trace.
    """
    h, w = mask.shape
    M = np.float32([[-1, 0, 2 * cx], [0, 1, 0]])
    flip = cv2.warpAffine(mask, M, (w, h))
    a = mask > 0
    b = flip > 0
    inter = int((a & b).sum())
    union = int((a | b).sum())
    return round(1.0 - inter / float(union or 1), 3)


def main():
    meta = json.load(open(INDEX, encoding="utf-8"))
    W, H = meta["frame"]
    cx = meta["centrelineX"]
    out = {"frame": [W, H], "centrelineX": cx,
           "source": meta["source"], "parts": []}

    print("  %-32s %6s %5s %6s %8s" %
          ("part", "rings", "pts", "asym", "px"))
    print("  " + "-" * 64)
    masks = {}
    for r in meta["parts"]:
        m = cv2.imread(os.path.join(PARTS, r["file"]), cv2.IMREAD_GRAYSCALE)
        if m is None:
            continue
        masks[r["key"]] = m
        rings = trace(m)
        npts = sum(len(x) for x in rings)
        asym = asymmetry(m, cx)
        out["parts"].append({
            "key": r["key"], "name": r["name"], "rgb": r["rgb"],
            "px": r["px"], "bbox": r["bbox"], "rings": len(rings),
            "points": npts, "asymmetry": asym, "d": path_d(rings)})
        print("  %-32s %6d %5d %6.3f %8d"
              % ("%d · %s" % (r["key"], r["name"]), len(rings), npts,
                 asym, r["px"]))

    # ---- mechanism references the build will need, measured ----
    mech = {}

    def span(key):
        m = masks.get(key)
        if m is None:
            return None
        ys, xs = np.nonzero(m)
        return {"x": [int(xs.min()), int(xs.max())],
                "y": [int(ys.min()), int(ys.max())]}

    mech["stem"] = span(144)
    mech["spring"] = span(18)
    mech["springSeat"] = span(19)
    mech["springAdjuster"] = span(74)
    mech["travelScale"] = span(32)

    # the stem axis, measured from the stem mask row by row
    sm = masks.get(144)
    if sm is not None:
        rows = []
        for y in range(sm.shape[0]):
            xs = np.nonzero(sm[y])[0]
            if len(xs):
                rows.append((y, float(xs.mean())))
        if rows:
            ax = float(np.median([x for _, x in rows]))
            mech["stemAxisX"] = round(ax, 1)
            mech["stemAxisVsCentreline"] = round(ax - cx, 1)

    # the diaphragm's rest centreline, dense, as the 657 does it
    dm = masks.get(3)
    if dm is not None:
        ys, xs = np.nonzero(dm)
        lx, rx = int(xs.min()), int(xs.max())
        cline, thick = [], []
        for x in range(lx, rx + 1, 3):
            col = np.nonzero(dm[:, x])[0]
            if len(col):
                cline.append([int(x), round(float(np.median(col)), 1)])
                thick.append(int(len(col)))
        mech["diaphragm"] = {
            "x": [lx, rx], "centreline": cline,
            "medianThickness": int(np.median(thick)) if thick else None}

    out["mechanism"] = mech

    with open(os.path.join(HERE, "refined-parts.json"), "w",
              encoding="utf-8", newline="\n") as fh:
        json.dump(out, fh, indent=1)

    # ---- a preview to look at, because a path string is unreadable ----
    svg = ['<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d" '
           'viewBox="0 0 %d %d">' % (W, H, W, H),
           '<rect width="%d" height="%d" fill="#fff"/>' % (W, H)]
    for p in sorted(out["parts"], key=lambda q: -q["px"]):
        r, g, b = p["rgb"]
        svg.append('<path d="%s" fill="rgb(%d,%d,%d)" fill-opacity="0.85" '
                   'stroke="#222" stroke-width="0.8" fill-rule="evenodd"/>'
                   % (p["d"], r, g, b))
    svg.append('<line x1="%.1f" y1="0" x2="%.1f" y2="%d" stroke="#000" '
               'stroke-width="0.6" stroke-dasharray="8 6"/>' % (cx, cx, H))
    svg.append("</svg>")
    with open(os.path.join(HERE, "refined-preview.svg"), "w",
              encoding="utf-8", newline="\n") as fh:
        fh.write("\n".join(svg))

    tot = sum(p["points"] for p in out["parts"])
    print("  " + "-" * 64)
    print("  %d parts, %d points total" % (len(out["parts"]), tot))
    worst = sorted(out["parts"], key=lambda p: -p["asymmetry"])[:4]
    print("  most asymmetric about x=%.1f: %s"
          % (cx, ", ".join("%s %.2f" % (p["name"], p["asymmetry"])
                           for p in worst)))
    print("  wrote refined-parts.json and refined-preview.svg")
    return 0


if __name__ == "__main__":
    sys.exit(main())
