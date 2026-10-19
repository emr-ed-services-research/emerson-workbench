# -*- coding: utf-8 -*-
"""Rebuild the diaphragm casings as constant-thickness shells.

    python pipeline/shell.py

Franz, 2026-10-18: "the upper and lower diaphragm casing are good, but
don't look the best. Look at how the 657's are. They look good, have
smooth edges and uniform thickness."

THE 657'S METHOD, APPLIED TO THE 667'S CASTINGS. From its README: "For
casting shells, edge finish comes from CONSTRUCTED geometry, not
smoothing." The recipe, and why each step is there:

  1. SYMMETRISE about the stem axis. A casing is a turned/cast part on
     one axis; the drawing's left-right difference is drafting tolerance.
  2. RIDGE. The shell's centreline is the ridge of the distance transform
     of the painted band -- the locus equidistant from both faces. This
     is what makes the thickness uniform: you build from the middle out,
     not by smoothing two edges independently and hoping they stay
     parallel.
  3. ORDER AND SMOOTH one half, walking the ridge from the lip inward and
     bridging the gaps that features leave. The 657 fits Schneider cubics
     here; this uses a resampled moving-average fit, which is the same
     idea with less machinery -- it is the ORDERING that matters.
  4. HORIZONTAL TANGENT AT THE AXIS, then mirror. Symmetry by
     construction, and no kink where the two halves meet.
  5. OFFSET +-t/2, with t measured from the ridge's own distance values.
     One thickness, measured, not assumed.

Franz also observed that the 657's upper casing is about the same shape
as the 667's lower one and vice versa. That follows from the action: the
657 is direct-acting with pressure above the diaphragm, the 667 reverse-
acting with pressure below, so the deep chamber and the shallow dish swap
ends. It is a check that the two models agree, not something to correct.
"""
from __future__ import annotations

import json
import os
import sys

import cv2
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
PARTS = os.path.join(HERE, "parts")

MIN_D = 5.0        # px: ridge points thinner than this are lip tips, not shell
SMOOTH = 21        # resampled points per side of the moving average
RESAMPLE = 160     # points along the half centreline


def symmetrise(mask, ax):
    h, w = mask.shape
    M = np.float32([[-1, 0, 2 * ax], [0, 1, 0]])
    return cv2.bitwise_or(mask, cv2.warpAffine(mask, M, (w, h)))


def ridge_points(mask):
    d = cv2.distanceTransform((mask > 0).astype(np.uint8), cv2.DIST_L2, 5)
    dil = cv2.dilate(d, np.ones((3, 3), np.float32))
    r = (d >= dil - 0.01) & (d > MIN_D)
    ys, xs = np.nonzero(r)
    return np.stack([xs, ys], 1).astype(float), d


def walk(pts, max_jump=140.0):
    """Order a cloud into a path, nearest neighbour from the leftmost."""
    if not len(pts):
        return pts
    rem = pts.copy()
    i = int(np.lexsort((rem[:, 1], rem[:, 0]))[0])
    out = [rem[i]]
    rem = np.delete(rem, i, 0)
    while len(rem):
        dd = np.linalg.norm(rem - out[-1], axis=1)
        j = int(dd.argmin())
        if dd[j] > max_jump:
            break
        out.append(rem[j])
        rem = np.delete(rem, j, 0)
    return np.array(out)


def resample(path, n):
    seg = np.linalg.norm(np.diff(path, axis=0), axis=1)
    t = np.concatenate([[0], np.cumsum(seg)])
    if t[-1] <= 0:
        return path
    u = np.linspace(0, t[-1], n)
    return np.stack([np.interp(u, t, path[:, 0]),
                     np.interp(u, t, path[:, 1])], 1)


def smooth(path, k=SMOOTH):
    """Moving average with the ends held, so the lip tip does not creep."""
    n = len(path)
    out = path.copy()
    for i in range(n):
        a, b = max(0, i - k), min(n, i + k + 1)
        wgt = min(i, n - 1 - i, k) / float(k) if k else 1.0
        out[i] = path[i] * (1 - wgt) + path[a:b].mean(0) * wgt
    return out


# NO OFFSET BAND. The first version offset the centreline +-t/2 into a
# closed polygon, and any wobble in the centreline became a visible
# ripple on both faces at once -- the casings came out as ribbons.
#
# The 657 does not do that either. Look at its casings: they are a
# centreline STROKED with a round cap. That is what gives all three
# things Franz asked for at once -- uniform thickness (one stroke
# width), rounded lips (round caps), and a clean edge (a wider pale
# stroke under a narrower body stroke). A stroke also tolerates a
# slightly imperfect centreline, where an offset polygon does not.


def build(key, name, ax):
    f = next((q for q in os.listdir(PARTS) if q.startswith("%03d-" % key)),
             None)
    if not f:
        return None
    m = cv2.imread(os.path.join(PARTS, f), cv2.IMREAD_GRAYSCALE)
    m = symmetrise(m, ax)
    m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((7, 7), np.uint8))

    pts, dist = ridge_points(m)
    if len(pts) < 40:
        return None
    half = pts[pts[:, 0] <= ax]
    path = walk(half)
    if len(path) < 10:
        return None
    path = smooth(resample(path, RESAMPLE))

    # horizontal tangent where it meets the axis: pull the last points
    # onto the axis and flatten, so the mirror joins without a kink.
    path[-1, 0] = ax
    for i in range(1, 7):
        path[-i, 1] = path[-1, 1]

    t = float(np.median([dist[int(round(y)), int(round(x))] * 2
                         for x, y in path
                         if 0 <= int(round(y)) < dist.shape[0]
                         and 0 <= int(round(x)) < dist.shape[1]]))

    mir = path.copy()[::-1]
    mir[:, 0] = 2 * ax - mir[:, 0]
    full = np.concatenate([path, mir[1:]], 0)
    d = "M " + " L ".join("%.1f,%.1f" % (x, y) for x, y in full)
    return {"key": key, "name": name, "thicknessPx": round(t, 1),
            "centrelinePoints": len(full), "centreline": d}


def main():
    dec = json.load(open(os.path.join(HERE, "declared.json"),
                         encoding="utf-8"))
    ax = dec["axisX"]
    out = {}
    for key, name in ((1, "Upper Diaphragm Casing"),
                      (64, "Lower Diaphragm Casing")):
        r = build(key, name, ax)
        if r:
            out[str(key)] = r
            print("  %-26s thickness %5.1f px, %d centreline points"
                  % (name, r["thicknessPx"], r["centrelinePoints"]))
    dec["declared"]["shells"] = {
        "axisX": ax, "parts": out,
        "rule": "centrelines from the distance-transform ridge, mirrored "
                "about the axis with a horizontal tangent at the join. "
                "The BUILD strokes them: one width, round caps for the "
                "lips, a pale wider stroke beneath for the edge -- which "
                "is how the 657's casings are drawn"}
    with open(os.path.join(HERE, "declared.json"), "w",
              encoding="utf-8", newline="\n") as fh:
        json.dump(dec, fh, indent=1)
    print("  wrote shells into declared.json")
    return 0


if __name__ == "__main__":
    sys.exit(main())
