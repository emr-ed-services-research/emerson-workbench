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

import refine  # the stage-6 tracer, so both stages trace identically

HERE = os.path.dirname(os.path.abspath(__file__))
MODEL = os.path.dirname(HERE)
VAULT = os.path.dirname(os.path.dirname(MODEL))
# the shared parts library -- finished geometry reused across models
sys.path.insert(0, os.path.join(VAULT, "55 - Interactive Models", "lib"))
import partlib  # noqa: E402
import castfinish  # noqa: E402
PARTS = os.path.join(HERE, "parts")
REFINED = os.path.join(HERE, "refined-parts.json")

KEY_CAPSCREW = 13     # hex hd cap screw
# 13's FIXED heads are hex too -- the moving one is excluded
# below, since it is a whole screw and is built separately.
HEX_NUT_KEYS = (13, 14, 69, 75)
# Keys 69 "Nut, Hex, Jam" and 75 "Nut, Hex" sit on the stem axis below the
# yoke: they are the stem-CONNECTION nuts, which lock the actuator stem to
# the valve stem. They exist only when the actuator is bolted to a valve,
# so they are valve-side and hide with the rest of it. Franz, 2026-10-19:
# "the valve stem nuts are just hanging in the air right now" -- they were,
# because they were the only valve-side hardware never marked .vside.
VSIDE_NUT_KEYS = (69, 75)
SEAL_KEYS = (8, 9, 70)
LIPPED = (1, 64)   # casings whose clamp lips get a round cap
BRIDGED = (1, 64)  # castings the stem/plate cut in front of
LIP_LIFT = 11      # px: opens a gap of ~9 for an 8 px diaphragm
LIP_CUT_Y = 302    # inside the wall's vertical run
LIP_X = 150        # block edge, clear of other geometry
VOID_WINDOW = (600, 430, 780, 1040)   # loading-connection area
CAPSCREW_R = 40.0     # px from the stem axis
KEY = {"yoke": 73, "spring": 18, "nameplate": 39, "stem": 144,
       "diaphragm": 3, "seat": 19, "adjuster": 74, "connector": 31,
       "scale": 32, "disk": 34, "upper": 1, "lower": 64, "plate": 4}


def width_profile(mask):
    """Row widths of a mask, as (y, xmin, xmax, width)."""
    ys, _xs = np.nonzero(mask)
    rows = []
    for y in range(int(ys.min()), int(ys.max()) + 1):
        r = np.nonzero(mask[y])[0]
        if len(r):
            rows.append((y, int(r.min()), int(r.max()),
                         int(r.max() - r.min() + 1)))
    return rows


def tiers(mask, n, tol=0.12):
    """Split a stepped part into n tiers of near-constant width.

    The 657's seat is a locating boss, a flange and a hub -- three
    rectangles, each one width. Reading those widths off the target's
    own mask is what lets the SAME construction be generated at the
    target's OWN dimensions, which is the whole point of a parametric
    part. Rows are grouped where the width holds within tol.
    """
    rows = width_profile(mask)
    groups = []
    for y, _a, _b, w in rows:
        if groups and abs(w - groups[-1][0]) <= tol * max(w, groups[-1][0]):
            g = groups[-1]
            g[0] = (g[0] * g[1] + w) / float(g[1] + 1)
            g[1] += 1
        else:
            groups.append([float(w), 1, y])
    groups.sort(key=lambda g: -g[1])
    keep = sorted(groups[:n], key=lambda g: g[2])
    return [(int(round(g[0])), int(g[1])) for g in keep]


def source_void(gt_path, shift_x=0.0):
    """The loading-connection void, taken from the SOURCE FIGURE.

    Franz, 2026-10-18: "your void connection is no good. It must have
    the same shape as the void that was provided with the original
    paint. I understand it wasn't painted, but the void shape is there.
    You must use it."

    He is right. The first version derived the void from what the
    mirror-OR would have added -- 112 px wide at x 630-741 -- which is
    not a passage, it is the DIFFERENCE between the two sides of the
    casting and has no reason to look like anything.

    The real shape is drawn in the figure even though it was never
    painted as a part: a port at y 427-533 feeding a channel 15 px wide
    down the right wall from y 560 to 1034. It is recovered as the
    enclosed background regions -- flood the figure's white from the
    border, and what stays white is cored -- selected by the sizes the
    passage actually has, then closed vertically to bridge the section
    hatching that cuts the channel into segments.
    """
    g = cv2.imread(gt_path, cv2.IMREAD_GRAYSCALE)
    if g is None:
        return None, []
    free = (1 - (g < 110).astype(np.uint8)).astype(np.uint8)
    cv2.floodFill(free, np.zeros((free.shape[0] + 2, free.shape[1] + 2),
                                 np.uint8), (0, 0), 0)
    n, lab, st, cen = cv2.connectedComponentsWithStats(free)
    void = np.zeros_like(free)
    got = []
    for i in range(1, n):
        x, y, w, h, a = st[i]
        if a < 200 or w > 90:
            continue
        cx, cy = cen[i]
        chan = 650 < cx < 700 and 540 < cy < 1060 and w < 45
        port = 615 < cx < 745 and 430 < cy < 545 and a < 2600
        if chan or port:
            void[lab == i] = 255
            got.append([int(x), int(y), int(w), int(h), int(a),
                        "channel" if chan else "port"])
    void = cv2.morphologyEx(void, cv2.MORPH_CLOSE,
                            np.ones((45, 1), np.uint8))
    if abs(shift_x) > 0.01:
        void = cv2.warpAffine(void,
                              np.float32([[1, 0, shift_x], [0, 1, 0]]),
                              (void.shape[1], void.shape[0]))
    return void, got


def nm_of(key):
    return {1: "upper casing", 64: "lower casing"}.get(key, str(key))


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


def best_axis(m, lo=505, hi=545):
    """The x that best mirrors this part onto itself, and how well."""
    h, w = m.shape
    best = (0.0, (lo + hi) / 2.0)
    for a2 in range(lo * 2, hi * 2 + 1):
        ax = a2 / 2.0
        M = np.float32([[-1, 0, 2 * ax], [0, 1, 0]])
        mir = cv2.warpAffine(m.astype(np.uint8), M, (w, h)) > 0
        u = int((m | mir).sum())
        v = int((m & mir).sum()) / float(u or 1)
        if v > best[0]:
            best = (v, ax)
    return best


def best_axis_stub():
    return None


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
    # TURNS COME FROM THE COIL PITCH, not from a blob count.
    #
    # This counted connected components with area > 300 and called the
    # answer half-turns. That is whatever the painting happened to
    # leave -- 14 blobs, reported as 7 turns. Franz, 2026-10-18: "11
    # total diagonally sloped coils showing from the front instead of
    # the current 7."
    #
    # Measured properly: the lobes down a column just inside the
    # spring's edge sit 58.5 px apart over a 639 px free length, which
    # is 10.9 coils. He counted 11 off the figure and the drawing
    # agrees.
    pitches = []
    for xc in range(x0 + 8, x0 + 24):
        col = mask[:, xc]
        idx = np.nonzero(col)[0]
        if len(idx) < 8:
            continue
        lob = [r for r in np.split(idx, np.nonzero(np.diff(idx) > 1)[0] + 1)
               if len(r) > 3]
        if len(lob) >= 4:
            pitches.append(float(np.median(np.diff([r.mean()
                                                    for r in lob]))))
    free = float(ys.max() - ys.min())
    pitch = float(np.median(pitches)) if pitches else 0.0
    turns = free / pitch if pitch > 1 else 0.0
    nhalf = int(round(turns * 2))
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
            "coilPitchPx": round(pitch, 1),
            "freeLengthPx": int(ys.max() - ys.min())}


def main():
    ref = json.load(open(REFINED, encoding="utf-8"))
    W, H = ref["frame"]
    mech = ref["mechanism"]
    axis = mech.get("stemAxisX", ref["centrelineX"])

    # THE AXIS IS DECIDED FIRST, because everything downstream is placed
    # against it -- the shaft, the spring, the shells. It used to be taken
    # from the stem alone, which drifts 13.5 px over its length, and the
    # result put the stem through the side of the bushing.
    # 144 (the stem) BELONGS HERE. Leaving it out left it on its painted
    # centre, 528.3, while the stem connector -- which IS symmetrised --
    # was aligned to 524.0. Franz: "the stem is off axis with the stem
    # connecter." A rod is a turned part; it is symmetrised like any
    # other, and then it shares the axis by construction.
    # 144 IS CONSTRUCTED, NOT SYMMETRISED. Mirror-OR widens any part
    # whose painted centre is off the axis, and the stem's nine pieces
    # drift from 522.7 at the top to 531.7 at the bottom. The union of a
    # drifting shaft with its own mirror came out 89 px wide where no
    # painted piece exceeds 72 -- Franz: "it is too wide especially at
    # the top of the stem... like the offset segments were used as a
    # total width". A shaft is one width on one axis; build it.
    SYM_KEYS = (1, 64, 4, 71, 7, 8, 9, 70, 19, 74, 34, 75, 69, 31, 2, 17)
    est = []
    for k in (1, 64, 4, 7, 73, 144, 18):
        m = load(k)
        if m is not None:
            v, a = best_axis(m)
            est.append((v, a))
    gax = (sum(v * a for v, a in est) / sum(v for v, _ in est)
           if est else axis)
    gax = round(gax * 2) / 2.0

    axis = gax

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
                           "view interrupts a sectioned wall. Rebuild the "
                           "wall from the CLEAN SIDE and put the plate back "
                           "as a button on it.")
            # FILL THE GAP IN THE MASK, AT THE WALL'S OWN x.
            #
            # Two earlier attempts were both wrong. A rectangle laid over
            # the top left the traced outline still carrying the recess,
            # so it read as a patch. Mirroring the right wall put the
            # repair at x 378-396 when the real wall runs 370-385 -- the
            # two sides are not that symmetric -- which is what detached
            # the nameplate from the housing.
            #
            # The wall exists above and below the gap at a known x, so
            # the fix is to draw IT into the mask and re-trace: the wall
            # becomes continuous in the geometry, at the place it
            # actually runs, and the plate sits on it.
            x_wall = (rep["xAbove"] + rep["xBelow"]) / 2.0
            th = rep["thickness"]
            filled = (yk.astype(np.uint8)) * 255
            # THE WALL TAPERS, SO THE REPAIR MUST TOO.
            # Franz, 2026-10-18: "Why is the inner curve wrong on the
            # left yoke anyways? The paint is exact."
            #
            # It is -- the repair was wrong. Measured on the painting,
            # the left wall runs x 368-383 above the recess and 370-385
            # below: it drifts 2 px right down the drawing. The repair
            # averaged those to a single 369 and filled a CONSTANT
            # rectangle, so it met the wall below correctly and sat 2 px
            # off the wall above, leaving a step in the inner curve
            # exactly where the fill begins.
            #
            # xAbove and xBelow were already measured and already in the
            # grammar; only the fill ignored them. Interpolated per row,
            # the repaired span now leaves the wall at the x it had and
            # arrives at the x it needs.
            xa = rep.get("xAbove", x_wall)
            xb = rep.get("xBelow", x_wall)
            ya, yb = rep["yFrom"] - 4, rep["yTo"] + 4
            for yv in range(ya, yb + 1):
                t = (yv - ya) / float(max(yb - ya, 1))
                xv = xa + (xb - xa) * t
                # exclusive end: an inclusive slice makes the wall
                # th+1 px wide and lands the inner edge a pixel inside
                # the painted one
                filled[yv, int(round(xv)):int(round(xv + th))] = 255
            filled = cv2.morphologyEx(filled, cv2.MORPH_CLOSE,
                                      np.ones((5, 5), np.uint8))
            # NOT SYMMETRISED. Reverted 2026-10-18 at Franz's
            # instruction -- "revert back to before you tried making
            # the yoke symmetric", the yoke only.
            #
            # Symmetry fills one-sided concavities, and the loading-
            # connection void IS one. Every attempt to keep both --
            # preserving regions by area, re-deriving the void from
            # the mirror difference, re-extracting it from the
            # figure, carrying the perimeter out to it -- traded one
            # defect for another. The repaired painted trace already
            # has the void right, which is what it looked like for
            # almost the whole build.
            #
            # The shoulder asymmetry stays. It is the drawing's own,
            # and it is smaller than what chasing it kept costing.
            # DE-LEAN THE YOKE. Franz, 2026-10-18: the shoulder (the
            # bump-out beside the spring seat) and its armpit (the
            # inner curve) do not match left to right.
            #
            # Measured, they cannot: the yoke's OWN centreline drifts
            # from 521 at the top to 535 at the bottom -- a 14 px lean
            # against a stem axis of 524 -- so at the shoulder the left
            # face sits 151 px from the axis and the right 164. The
            # source has it, the painting reproduces it exactly, and
            # the trace is faithful to both. It is the drawing leaning,
            # not a defect in any of them.
            #
            # A PER-ROW SHIFT, NOT A MIRROR. Shifting each row onto the
            # axis removes the lean while every feature travels with
            # its row -- so the loading-connection void survives intact,
            # which is what mirroring destroyed. The lean is 14 px over
            # 1280 rows (0.6 degrees), so the shear it introduces in
            # near-vertical edges is well under a pixel.
            rows, cs = [], []
            for yv in range(filled.shape[0]):
                r = np.nonzero(filled[yv])[0]
                if len(r) < 2 or (r.max() - r.min()) < 120:
                    continue
                rows.append(yv)
                cs.append((r.min() + r.max()) / 2.0)
            if len(rows) > 50:
                rows = np.array(rows, float)
                cs = np.array(cs, float)
                for _ in range(3):           # robust fit
                    k, b0 = np.polyfit(rows, cs, 1)
                    res = np.abs(cs - (k * rows + b0))
                    keep = res <= max(3.0, 2.5 * np.median(res))
                    rows, cs = rows[keep], cs[keep]
                k, b0 = np.polyfit(rows, cs, 1)
                out_m = np.zeros_like(filled)
                for yv in range(filled.shape[0]):
                    dxv = gax - (k * yv + b0)
                    src = filled[yv]
                    if abs(dxv) < 0.5:
                        out_m[yv] = src
                    else:
                        out_m[yv] = np.roll(src, int(round(dxv)))
                filled = out_m
                rep["deLean"] = {
                    "slopePxPerRow": round(float(k), 5),
                    "leanTopPx": round(float(k * 500 + b0 - gax), 1),
                    "leanBottomPx": round(float(k * 1750 + b0 - gax), 1),
                    "rule": "per-row shift onto the stem axis: removes "
                            "the drawing's lean without mirroring, so "
                            "one-sided features (the loading-connection "
                            "void) travel with their row and survive"}
                print("  yoke: de-leaned (%.1f px top, %.1f px bottom) "
                      "by per-row shift onto x=%.1f"
                      % (k * 500 + b0 - gax, k * 1750 + b0 - gax, gax))
            cv2.imwrite(os.path.join(PARTS, "sym-073.png"), filled)
            rep["file"] = "sym-073.png"
            rep["d"] = refine.path_d(refine.trace(filled))
            rep["wallX"] = [round(x_wall, 1), round(x_wall + th, 1)]
            rep["method"] = ("gap filled at the wall's own x, "
                             "INTERPOLATED from xAbove to xBelow -- the "
                             "wall drifts 2 px over this span and a "
                             "constant fill left a step in the inner "
                             "curve")
        out["declared"]["yokeWallRepair"] = rep
        # The plate sits ON the repaired wall. Its painted x started left
        # of the wall because the recess it sat in is set back; on a
        # continuous wall it belongs against the wall's outer face.
        wx = (rep or {}).get("wallX")
        if wx:
            pw = int(xs.max() - xs.min())
            px_ = wx[0] - pw + (wx[1] - wx[0])
        else:
            px_ = int(xs.min())
            pw = int(xs.max() - xs.min())
        out["declared"]["nameplateButton"] = {
            "x": [int(px_), int(px_ + pw)], "y": [y0, y1],
            "w": pw, "h": int(y1 - y0),
            "onWallX": wx,
            "note": "a plate on the wall, not a cut through it"}

    # ---- grammar 1b: the stem is ONE rod ----
    # Franz, 2026-10-18: "the stem is not 1 component right now, just
    # segments." Measured: the painted stem is nine pieces separated by
    # eight regular ~25 px gaps between y 639 and 1077. Those are not
    # breaks in the rod, they are where the SPRING COILS CROSS IN FRONT
    # OF IT. The 657 handles the same thing by DOM order -- the rod is
    # drawn between the back and front coil layers, so the coil occludes
    # it without the rod ever being cut. So the gaps are bridged, and the
    # build keeps the rod behind the front coils.
    sm = load(KEY["stem"])
    if sm is not None:
        n, _, st, _ = cv2.connectedComponentsWithStats(
            sm.astype(np.uint8), 8)
        col = sm[:, :].any(axis=1)
        gaps = []
        y = 0
        while y < len(col):
            if not col[y]:
                z = y
                while z < len(col) and not col[z]:
                    z += 1
                if 4 < z - y < 60 and col[:y].any() and col[z:].any():
                    gaps.append([int(y), int(z)])
                y = z
            else:
                y += 1
        out["declared"]["stemIsOneRod"] = {
            "piecesPainted": int(n - 1), "gapsBridged": len(gaps),
            "gaps": gaps,
            "rule": "the coil crossing the rod is occlusion, not a break; "
                    "bridge the gaps and draw the rod behind the front "
                    "coils (657 grammar)"}

    # ---- grammar 2: the spring, parametric ----
    sp = load(KEY["spring"])
    if sp is not None:
        out["declared"]["spring"] = spring_params(sp, axis)

    # ---- grammar 8: THE DIAPHRAGM CLAMP ----
    # Franz, 2026-10-18: "the 667 casing lips that clamp the diaphragm
    # need to be basically identically structured" to the 657's.
    #
    # The 657's clamp, read off its model: two flat flanges, PARALLEL,
    # FLUSH AT THE TIP, each with its own pale rim, and the diaphragm
    # running out between them to the same tip. The 667's painted flanges
    # end at different x (63 and 60) and the diaphragm's stroke sits over
    # the joint rather than in it, so it reads as a line lying on the
    # upper flange instead of a member clamped between two.
    #
    # Measured here so the build can flush them and terminate the
    # diaphragm with them, rather than each part ending wherever the
    # painting happened to stop.
    upm, lom, dim = load(1), load(64), load(KEY["diaphragm"])
    if upm is not None and lom is not None and dim is not None:
        def tip(m):
            ys, xs = np.nonzero(m)
            return int(xs.min()), int(xs.max())
        ul, ur = tip(upm)
        ll, lr = tip(lom)
        dl, dr = tip(dim)
        out["declared"]["diaphragmClamp"] = {
            "leftTip": int(max(ul, ll)),      # the inner of the two
            "rightTip": int(min(ur, lr)),
            "painted": {"upper": [ul, ur], "lower": [ll, lr],
                        "diaphragm": [dl, dr]},
            "rule": "657 clamp: the flanges and the diaphragm all stop at "
                    "one tip, so the joint reads as clamped rather than "
                    "as three parts that happen to overlap",
        }

    # ---- grammar 5: THE SCALE PLATE CALIBRATES THE TRAVEL ----
    # The 657's build says it plainly: "10 graduations (the real plate);
    # zero is the header edge itself, the 10th mark lands at rated
    # travel." That is a statement about how Fisher draws these plates,
    # so it reads the 667's plate too -- and it turns the drawing into a
    # ruler, which is what the model was missing. Measured here from the
    # ink, not assumed: ticks on the plate's left edge, grouped.
    sc = load(KEY["scale"])
    if sc is not None:
        ys, xs = np.nonzero(sc)
        x0, y0, y1 = int(xs.min()), int(ys.min()), int(ys.max())
        g = cv2.imread(os.path.join(os.path.dirname(HERE), "ground-truth",
                                    "s0_crop_cleaned.png"),
                       cv2.IMREAD_GRAYSCALE)
        ink = g < 128
        rows = []
        for y in range(y0, y1 + 1):
            r = np.nonzero(ink[y, x0:x0 + 26])[0]
            if not len(r) or r[0] > 3:
                continue
            run = 1
            for k in range(1, len(r)):
                if r[k] == r[k - 1] + 1:
                    run += 1
                else:
                    break
            if run >= 4:
                rows.append((y, run))
        grp, cur = [], [rows[0]] if rows else []
        for t in rows[1:]:
            if t[0] - cur[-1][0] <= 2:
                cur.append(t)
            else:
                grp.append(cur)
                cur = [t]
        if cur:
            grp.append(cur)
        # the first group is the plate's own header edge, not a graduation
        marks = [sum(t[0] for t in gi) / len(gi) for gi in grp]
        lens = [max(t[1] for t in gi) for gi in grp]
        if len(marks) >= 3:
            grads = marks[1:]
            pitch = float(np.median(np.diff(grads)))
            zero = grads[0] - pitch
            out["declared"]["travelScale"] = {
                "plate": [int(xs.min()), y0, int(xs.max()), y1],
                "graduations": len(grads),
                "pitchPx": round(pitch, 2),
                "zeroY": round(zero, 1),
                "ratedY": round(grads[-1], 1),
                "ratedTravelPx": round(grads[-1] - zero, 1),
                "longMarks": [i + 1 for i, L in enumerate(lens[1:])
                              if L > 11],
                "rule": "657 grammar: zero at the header edge, the last "
                        "graduation at rated travel -- so the plate is a "
                        "ruler and px-per-inch follows from the size's "
                        "rated travel in the IOM table",
            }

    # ---- grammar 3: the diaphragm, verbatim ----
    if mech.get("diaphragm"):
        d = dict(mech["diaphragm"])
        d["rule"] = ("rendered verbatim at rest, warped piecewise under "
                     "stroke, never re-approximated (657 grammar)")
        out["declared"]["diaphragm"] = d

        # ---- THE DIAPHRAGM IS A DISC: SYMMETRISE IT ----
        # Franz, 2026-10-18: "the diaphragm doesn't seem to be under the
        # upper plate on the right side."
        #
        # The casings were symmetrised and the diaphragm was not, so its
        # two clamped ends ended up 9 px apart -- left y 333, right 324.
        # Measured against the symmetrised flanges, the left end sits in
        # the joint (331-338, flanges 310-330 and 329-350) and the right
        # end sits INSIDE the upper flange (321-328). A diaphragm is a
        # disc; its section is symmetric about the axis.
        C = np.array(d["centreline"], float)
        xs, ysv = C[:, 0], C[:, 1]
        mir = np.interp(2 * gax - xs, xs, ysv, left=np.nan, right=np.nan)
        ok = ~np.isnan(mir)
        before = float(np.nanmean(np.abs(ysv[ok] - mir[ok])))
        ysv = np.where(ok, (ysv + np.nan_to_num(mir)) / 2.0, ysv)
        C = np.stack([xs, ysv], 1)
        d["centreline"] = [[round(float(a), 1), round(float(b), 1)]
                           for a, b in C]
        d["symmetrised"] = {"meanAsymmetryBeforePx": round(before, 1),
                            "rule": "a diaphragm is a disc; its section "
                                    "is symmetric about the axis"}

        # ---- ZONES, AS THE 657 DECLARES THEM ----
        # clamp leg (fixed) | fold, rolling at HALF the plate rate |
        # inner wall | plate section. Taken from this drawing's own
        # centreline: the leg is flat at the clamp height, the fold is
        # where it peaks, the plate section is where it levels off.
        upm = load(1)
        half = C[C[:, 0] <= gax]
        legY = float(np.median(half[half[:, 0] < half[0, 0] + 60][:, 1]))
        peak_i = int(np.argmin(half[:, 1]))
        peakX = float(half[peak_i, 0])
        plateY = float(np.median(half[-40:, 1]))
        # THE LEG IS WHERE IT IS ACTUALLY CLAMPED, not where the curve
        # happens to depart. Measured: the last column at which BOTH
        # flanges still have material within 15 px of the centreline.
        # Reading it off the curve's shape instead gave x 66, which is
        # inside the clamp and would let the fold start under the
        # flange.
        lom = load(64)
        legEnd = float(half[0, 0])
        for x, y in half:
            c = int(round(x))
            gu = np.nonzero(upm[:, c])[0] if upm is not None else []
            gl = np.nonzero(lom[:, c])[0] if lom is not None else []
            gu = gu[np.abs(gu - y) <= 15]
            gl = gl[np.abs(gl - y) <= 15]
            if len(gu) and len(gl):
                legEnd = float(x)
            elif x > half[0, 0] + 10:
                break
        after = half[peak_i:]
        pl = after[np.abs(after[:, 1] - plateY) < 4]
        plateX = float(pl[0, 0]) if len(pl) else float(half[-1, 0])

        # ---- THE DRAPE CEILING ----
        # THE 667 RETRACTS, so its diaphragm deflects UP and the surface
        # that stops it is the UPPER casing's inner face -- a ceiling,
        # not the 657's floor. Rubber cannot pass metal either way.
        ceil = []
        for x, y in C:
            col = np.nonzero(upm[:, int(round(x))])[0] if upm is not None else []
            col = col[col < y - 1] if len(col) else []
            ceil.append(int(col.max()) if len(col) else None)
        d["zones"] = {"legY": round(legY, 1), "legEnd": round(legEnd, 1),
                      "peakX": round(peakX, 1), "plateX": round(plateX, 1),
                      "axis": gax,
                      "rule": "657 grammar: clamp leg fixed, fold rolls "
                              "at half the plate rate, plate section "
                              "travels fully"}
        d["ceiling"] = ceil
        print("  diaphragm: asymmetry %.1f -> 0 px; zones leg<=%.0f "
              "peak %.0f plate>=%.0f; ceiling on %d/%d points"
              % (before, legEnd, peakX, plateX,
                 sum(1 for c in ceil if c is not None), len(ceil)))

    # ---- grammar 4: SYMMETRIC BY CONSTRUCTION, THEN ALIGNED ----
    # Franz, 2026-10-18: "the stem is not centered, or the parts around it
    # aren't". Both, and the cause is in the drawing. Measured by finding
    # the x that best mirrors each part onto itself:
    #
    #     upper casing 520.0   lower casing 517.5   upper plate 520.0
    #     bushing      522.5 (self-IoU 0.908, the most reliable)
    #     yoke         530.0   stem         530.0   spring      526.5
    #
    # The UPPER assembly sits around 520 and the LOWER around 530 -- the
    # figure is skewed about 10 px top to bottom. One axis for everything
    # therefore leaves one end wrong, and leaving each part on its own
    # axis leaves them misaligned with each other, which is what put the
    # stem through the side of the bushing.
    #
    # So: mirror each part about ITS OWN axis, which makes it internally
    # true, then TRANSLATE it so that axis lands on one global axis. Clean
    # first, then align. The global axis is the self-IoU-weighted mean of
    # the estimates, which is the drawing's own best compromise rather
    # than a part picked by hand.
    sym = {}
    for k in SYM_KEYS:
        m = load(k)
        if m is None:
            continue
        h, w = m.shape
        v, pax = best_axis(m)
        M = np.float32([[-1, 0, 2 * pax], [0, 1, 0]])
        mir = cv2.warpAffine(m.astype(np.uint8), M, (w, h))
        both = ((m.astype(np.uint8) | mir) * 255)
        if abs(gax - pax) > 0.01:          # align onto the global axis
            T = np.float32([[1, 0, gax - pax], [0, 1, 0]])
            both = cv2.warpAffine(both, T, (w, h))
        both = cv2.morphologyEx(both, cv2.MORPH_CLOSE,
                                np.ones((5, 5), np.uint8))
        if k in BRIDGED:
            # A CASTING IS ONE CASTING. The stem and plate cross in
            # front of the lower casing's bottom, so its mask arrives in
            # four pieces with a 188 px hole at the axis, and tracing
            # them gives each its own rounded end -- the part reads as
            # broken instead of hidden. Rejoined here; the occluding
            # parts are drawn after it and hide the bridge.
            n0 = cv2.connectedComponents(
                (both > 0).astype(np.uint8))[0] - 1
            both = castfinish.bridge_occlusion(both)
            n1 = cv2.connectedComponents(
                (both > 0).astype(np.uint8))[0] - 1
            if n0 != n1:
                print("  %s: %d painted pieces rejoined into %d"
                      % (nm_of(k), n0, n1))
        if k == 1:
            # RAISE THE UPPER LIP so the diaphragm has a layer to sit
            # in. Measured, the clamp had NO gap at all: upper lip
            # bottom 329-330, lower lip top 330-331. The 657 leaves
            # 13-14 px for a 9 px diaphragm; this opens ~12 for an 8 px
            # one. The lip, its 90 degree curve and the bottom of the
            # wall move as one rigid block, cut inside the wall's
            # VERTICAL run (y 270-300, constant 15 px wide) so the
            # curve is translated, never reshaped.
            both = castfinish.raise_lip(both, gax, LIP_LIFT,
                                        cut_y=LIP_CUT_Y, lip_x=LIP_X)
            print("  upper casing: clamp lip raised %d px (curve "
                  "translated, not reshaped)" % LIP_LIFT)
        if k in LIPPED:
            # ROUND THE CLAMP LIPS. Franz, 2026-10-18: "the bottom one
            # especially at the tip is not rounded." Both source figures
            # cut the lip square; the 657's MODEL rounds it because its
            # casings are a stroked centreline with round caps, and that
            # is the baseline convention being carried across.
            both = castfinish.round_lips(both)
        ys, xs = np.nonzero(both)
        if not len(xs):
            continue
        sym[k] = {"px": int((both > 0).sum()), "paintedPx": int(m.sum()),
                  "ownAxis": pax, "selfIoU": round(v, 3),
                  "shiftedBy": round(gax - pax, 1),
                  "bbox": [int(xs.min()), int(ys.min()),
                           int(xs.max()), int(ys.max())],
                  "file": "sym-%03d.png" % k,
                  "d": refine.path_d(refine.trace(both))}
        cv2.imwrite(os.path.join(PARTS, "sym-%03d.png" % k), both)
    out["declared"]["symmetric"] = {
        "globalAxisX": gax, "parts": sym,
        "rule": "each part mirrored about its own best axis, then "
                "translated onto one global axis: internally true AND "
                "concentric with the others"}
    # ---- grammar 3b: THE STEM AS ONE SHAFT ----
    # Franz, 2026-10-18 (and before): "the stem needs to be a single
    # shaft like the 657's", "it looks warped at the top like it
    # stretched into a forked tip".
    #
    # Both symptoms are the same cause. The painted mask is nine pieces
    # (the coil crosses in front) whose centres drift 9 px down the
    # drawing, so mirroring them about one axis unions each piece with
    # an offset copy of itself: the shaft swells, and at the top the
    # socket's two walls fork.
    #
    # Measured from the painting instead: each piece is 65-72 px wide,
    # median 66. The section opens into a socket at the top and a bore
    # at the bottom -- both are open-ended concavities, not holes.
    sm = load(KEY["stem"])
    if sm is not None:
        nlab2, lab2, st2, _c2 = cv2.connectedComponentsWithStats(
            sm.astype(np.uint8))
        widths = [st2[i][2] for i in range(1, nlab2) if st2[i][4] > 200]
        sw = int(np.median(widths))
        yy = np.nonzero(sm.any(1))[0]
        y_top, y_bot = int(yy.min()), int(yy.max())

        def _runs(y):
            r = np.nonzero(sm[y])[0]
            if not len(r):
                return []
            return np.split(r, np.nonzero(np.diff(r) > 1)[0] + 1)

        def _feature(rng):
            gaps, end = [], None
            for y in rng:
                q = _runs(y)
                if len(q) == 2:
                    gaps.append(q[1].min() - q[0].max() - 1)
                elif len(q) == 1 and abs(y - rng[0]) > 8:
                    end = y
                    break
            return (int(np.median(gaps)) if gaps else 0,
                    end if end is not None else rng[-1])

        sock_w, sock_end = _feature(range(y_top, y_top + 400))
        bore_w, bore_end = _feature(range(y_bot, y_bot - 400, -1))
        shaft = np.zeros_like(sm, np.uint8)
        cv2.rectangle(shaft, (int(gax - sw / 2), y_top),
                      (int(gax + sw / 2), y_bot), 255, -1)
        cv2.rectangle(shaft, (int(gax - sock_w / 2), y_top - 2),
                      (int(gax + sock_w / 2), sock_end), 0, -1)
        cv2.rectangle(shaft, (int(gax - bore_w / 2), bore_end),
                      (int(gax + bore_w / 2), y_bot + 2), 0, -1)
        # keys match build.py's build_shaft(), which already carries
        # the construction and its reasoning
        out["declared"]["stemShaft"] = {
            "key": KEY["stem"], "axisX": gax, "widthPx": sw,
            "yTop": y_top, "yBottom": y_bot,
            "capScrewSocket": {"widthPx": sock_w,
                               "depthPx": sock_end - y_top},
            "valveStemBore": {"widthPx": bore_w,
                              "depthPx": y_bot - bore_end},
            "paintedWidths": [int(w) for w in widths],
            "rule": "a shaft is ONE width on ONE axis. Width is the "
                    "median painted piece width; the socket and bore "
                    "are open-ended concavities measured from the "
                    "section. Never symmetrise a multi-piece part -- "
                    "the mirror-OR widens it"}
        cv2.imwrite(os.path.join(PARTS, "shaft-144.png"), shaft)
        print("  stem shaft: %d wide on x=%.1f, y %d..%d; socket %dx%d, "
              "bore %dx%d" % (sw, gax, y_top, y_bot, sock_w,
                              sock_end - y_top, bore_w, y_bot - bore_end))

    # ---- grammar 3c: THE VALVE STEM ----
    # Franz, 2026-10-18: the valve, valve stem, stem connector and
    # indicator disk have to be ready for the microlearning, mirroring
    # the 657's coupling stage.
    #
    # The connector, disk and both nuts are already here and already
    # traced from this figure. What was missing is the stem they clamp.
    #
    # WIDTH COMES FROM THE BORE IT ENTERS, not from the IOM table, and
    # the two disagree: size 30 is a 3/8 in valve stem, and the travel
    # plate calibrates at 152 px/in, so 3/8 in would be 57 px -- while
    # the bore drawn in the figure is 27. The figure's bore is simply
    # not drawn to the travel scale. The 657 met the same thing and
    # resolved it the same way, its valve stem being 40 px rather than
    # its own IOM dimension ("all dims measured from the painted
    # masks"). Recorded here rather than reconciled, because the
    # drawing is the authority for how the model LOOKS and the plate is
    # the authority for what it MEASURES.
    sh = out["declared"].get("stemShaft")
    if sh:
        bore = sh["valveStemBore"]
        top = sh["yBottom"] - bore["depthPx"]      # up inside the bore
        out["declared"]["valveStem"] = {
            "axisX": gax, "widthPx": bore["widthPx"],
            "yTop": top, "yBottom": int(ref["frame"][1]),  # extended below
            "iomStemIn": "3/8", "iomWouldBePx": 57,
            "rule": "sized to the bore it enters (27 px). The IOM's "
                    "3/8 in would be 57 px at the plate's 152 px/in, so "
                    "the figure's bore is not drawn to the travel scale"}
        print("  valve stem: %d px wide, y %d..%d (bore-sized; the IOM's "
              "3/8 in would be 57 px)"
              % (bore["widthPx"], top, ref["frame"][1]))

    # ---- grammar 3d: THE BONNET MOUNTING STACK ----
    # easy-e IOM D100397X012, Figure 8 "Typical Bonnets", PLAIN BONNET
    # panel, keyed to Table 13 -- the same source the 657's coupling
    # stage used. Table 11 of that manual pairs a 3/8 in stem with a
    # 2-1/8 in yoke boss, which is exactly this actuator's size 30, so
    # it is the bonnet a 667-30 mounts on.
    #
    # Proportioned off Figure 8's own valve stem and rebuilt on the
    # 667's, since that is the one dimension both drawings carry.
    vs = out["declared"].get("valveStem")
    yk = load(KEY["yoke"])
    if vs and yk is not None:
        # the boss is the SOLID run at the yoke's bottom -- the neck
        # goes up inside it and the locknut bears down on its top
        rows_solid = [y for y in range(yk.shape[0])
                      if yk[y].any()
                      and len(np.split(np.nonzero(yk[y])[0],
                              np.nonzero(np.diff(np.nonzero(yk[y])[0])
                                         > 1)[0] + 1)) == 1]
        boss_bottom = int(max(rows_solid))
        boss_top = int(min(y for y in rows_solid
                           if y > boss_bottom - 120))
        # THE 657'S MOUNT, not a fresh build of easy-e Figure 8.
        # Franz, 2026-10-18: "Why aren't you just using the 657 one.
        # It's close enough for now." The first attempt rebuilt the
        # whole figure, got the assembly order wrong, and was still a
        # pile of rectangles. The 657's is three parts and signed off.
        parts, bot = partlib.bonnet_mount(gax, boss_top, boss_bottom,
                                          vs["widthPx"])
        faces = partlib.locknut_faces(gax, boss_top, vs["widthPx"])
        out["declared"]["bonnetStack"] = {
            "assembly": "bonnet on the body; a threaded neck rises from "
                        "it; the yoke base wraps DOWN around the neck "
                        "and rests on the bonnet; the yoke locknut "
                        "threads on above the base and tightens it "
                        "down; the packing flange studs rise past the "
                        "base with nuts on top, so the packing is "
                        "adjusted from ABOVE the actuator (Franz, "
                        "2026-10-18)",
            "source": "the 657 Working Model's own mount (itself from "
                      "easy-e IOM D100397X012 Figure 8, keys per "
                      "Table 13), rebuilt on the 667's valve stem",
            "locknutFaces": [[round(v, 1) for v in f] for f in faces],
            "axisX": gax, "bottomY": round(bot, 1),
            "stemWidthPx": vs["widthPx"],
            "bossY": [boss_top, boss_bottom],
            "parts": [{"name": n, "key": k, "d": dd,
                       "behind": bool(bk)}
                      for n, k, dd, bk in parts],
            "rule": "proportioned from Figure 8 against its own valve "
                    "stem, rebuilt on the 667's -- the IOM's physical "
                    "sizes do not scale to either figure"}
        # threads on the neck's exposed run, and the muted valve body
        nk = next((q for q in parts if q[0] == "Bonnet neck"), None)
        if nk:
            import re as _r
            q = _r.findall(r"(-?\d+\.?\d*),(-?\d+\.?\d*)", nk[2])
            nx = [float(a) for a, b in q]
            ny = [float(b) for a, b in q]
            out["declared"]["bonnetStack"]["neckThreads"] = [
                [round(v, 1) for v in t] for t in
                partlib.neck_threads(gax, max(nx) - min(nx), min(ny),
                                     boss_top - 2, vs["widthPx"])]
        sil_top = bot - 12.0 * (vs["widthPx"] / 40.0)
        sil = partlib.valve_silhouette(gax, sil_top, vs["widthPx"])
        sq = __import__("re").findall(r"(-?\d+\.?\d*),(-?\d+\.?\d*)", sil)
        sil_bot = max(float(b) for a, b in sq)
        out["declared"]["valveSilhouette"] = {
            "source": "Fisher 657 Working Model, class=vsil -- the "
                      "deliberately muted, non-cutaway body; it is "
                      "context, not the subject",
            "d": sil, "topY": round(sil_top, 1),
            "bottomY": round(sil_bot, 1)}
        print("  valve body: muted silhouette from the 657, y %.0f..%.0f"
              % (sil_top, sil_bot))
        out["frameExtendedTo"] = int(sil_bot + 30)
        # the stem runs THROUGH the bonnet to the plug below, so it has
        # to reach the new frame bottom -- it was cut at the old one,
        # which left it stopping inside the packing
        vs["yBottom"] = int(sil_bot + 30)
        print("  bonnet stack: %d parts, boss y %d..%d, stack to "
              "%.0f; frame extends to %d"
              % (len(parts), boss_top, boss_bottom, bot,
                 bot + 40))

    # ---- grammar 4a: THE CAP SCREW THAT MOVES ----
    # Franz, 2026-10-18: "The cap screw screws into the top of the stem
    # and moves during actuation as a part of the stem/plate assembly."
    #
    # The painted mask carries every hex head in the drawing -- the one
    # threaded into the stem top AND the eight that bolt the casings
    # together. The stem one travels; the casing ones never move.
    #
    # They separate on distance from the stem axis, and the gap is not
    # close: the stem screw sits 3.9 px off it, the nearest casing bolt
    # 75.1. Any radius in between splits them, so 40 is a safe middle
    # rather than a tuned number.
    csm = load(KEY_CAPSCREW)
    if csm is not None:
        nlab, lab, st, cen = cv2.connectedComponentsWithStats(
            csm.astype(np.uint8))
        mv = np.zeros_like(csm, np.uint8)
        fx = np.zeros_like(csm, np.uint8)
        nm = nf = 0
        for i in range(1, nlab):
            near = abs(cen[i][0] - gax) <= CAPSCREW_R
            (mv if near else fx)[lab == i] = 255
            if near:
                nm += 1
            else:
                nf += 1
        # THE MOVING SCREW IS GENERATED. Profiled on its own mask:
        # head 73x32, plain shank 46x79, thread 38x92, and its painted
        # centre sits at 519.1 against the axis at 524 -- which is the
        # "not centered" Franz saw. Built on the axis, in three real
        # sections rather than one blob.
        mv_lab = [i for i in range(1, nlab)
                  if abs(cen[i][0] - gax) <= CAPSCREW_R]
        if mv_lab:
            i0 = max(mv_lab, key=lambda q: st[q][4])
            sub = (lab == i0)
            yy2 = np.nonzero(sub.any(1))[0]
            prof = []
            for y in range(int(yy2.min()), int(yy2.max()) + 1):
                r = np.nonzero(sub[y])[0]
                if len(r):
                    prof.append((y, int(r.max() - r.min() + 1)))
            ws = np.array([w for _y, w in prof])
            top0 = prof[0][0]
            hw0 = int(np.percentile(ws, 97))
            hh0 = int(sum(1 for _y, w in prof if w > hw0 * 0.80))
            rest = [w for _y, w in prof[hh0:]]
            sw0 = int(np.percentile(rest, 85)) if rest else hw0 // 2
            tw0 = int(np.percentile(rest, 25)) if rest else sw0
            sh0 = int(sum(1 for w in rest if w > (sw0 + tw0) / 2.0))
            th0 = len(rest) - sh0
            body, faces, span = partlib.cap_screw(
                gax, top0, (hw0, hh0), (sw0, sh0), (tw0, th0))
            out["declared"]["capScrewMoving"] = {
                "cx": gax, "top": top0,
                "head": [hw0, hh0], "shank": [sw0, sh0],
                "thread": [tw0, th0],
                "paintedCx": round(float(cen[i0][0]), 1),
                "d": body,
                "faces": [[round(v, 1) for v in f] for f in faces],
                "threadSpan": [round(v, 1) for v in span],
                "rule": "hex head across corners + plain shank + "
                        "threaded shank, built on the stem axis"}
            print("  cap screw (moving): head %dx%d, shank %dx%d, "
                  "thread %dx%d; painted centre %.1f -> axis %.1f"
                  % (hw0, hh0, sw0, sh0, tw0, th0, cen[i0][0], gax))
        out["declared"]["capScrewSplit"] = {
            "key": KEY_CAPSCREW, "radiusPx": CAPSCREW_R,
            "moving": refine.path_d(refine.trace(mv)) if nm else "",
            "fixed": refine.path_d(refine.trace(fx)) if nf else "",
            "movingParts": nm, "fixedParts": nf,
            "rule": "the head threaded into the stem top rides with the "
                    "stem/plate assembly; the casing bolts are fixed. "
                    "Split on distance from the stem axis -- 3.9 px vs "
                    "75.1 px, so the classes do not overlap"}
        print("  cap screws: %d moving with the stem, %d fixed" % (nm, nf))

    # ---- SEAT THE DIAPHRAGM LEGS IN THE CLAMP GAP ----
    # Runs HERE, after the casings exist. Measuring the gap inside the
    # diaphragm grammar read the painted masks -- before the lip was
    # raised -- and returned the old touching-lips centre, so the legs
    # did not move into the gap that had just been opened for them.
    dia = out["declared"].get("diaphragm")
    if dia and 1 in sym and 64 in sym:
        upS = cv2.imread(os.path.join(PARTS, "sym-001.png"),
                         cv2.IMREAD_GRAYSCALE)
        loS = cv2.imread(os.path.join(PARTS, "sym-064.png"),
                         cv2.IMREAD_GRAYSCALE)
        Cd = np.array(dia["centreline"], float)
        zn = dia["zones"]
        gcs = []
        for xg in range(int(Cd[0, 0]) + 8, int(zn["legEnd"]) - 4):
            cu = np.nonzero(upS[:, xg])[0]
            cl = np.nonzero(loS[:, xg])[0]
            cu = cu[cu < 400]
            if not len(cu) or not len(cl):
                continue
            ub = cu.max()
            below = cl[cl > ub]
            if len(below):
                gcs.append((ub + below.min()) / 2.0)
        if gcs:
            gc = float(np.median(gcs))
            dy0 = gc - zn["legY"]
            le, pk = zn["legEnd"], zn["peakX"]
            for ii in range(len(Cd)):
                xv = Cd[ii, 0]
                xr = xv if xv <= gax else 2 * gax - xv
                t2 = (1.0 if xr <= le
                      else (1.0 - (xr - le) / max(pk - le, 1.0)
                            if xr < pk else 0.0))
                Cd[ii, 1] += dy0 * t2
            dia["centreline"] = [[round(float(a), 1), round(float(b), 1)]
                                 for a, b in Cd]
            dia["zones"]["legY"] = round(gc, 1)
            # THE CEILING MUST BE RECOMPUTED TOO. It was measured in
            # the diaphragm grammar from the PAINTED upper casing,
            # whose lip bottom is y 330 -- so the drape pinned the
            # diaphragm at 335 and it stayed sitting on the lower lip
            # no matter where the legs were seated. Same stale-input
            # mistake as the gap measurement, one layer down.
            dia["ceiling"] = [
                (int(np.nonzero(upS[:, int(round(xv))])[0]
                     [np.nonzero(upS[:, int(round(xv))])[0] < yv - 1].max())
                 if len(np.nonzero(upS[:, int(round(xv))])[0]
                        [np.nonzero(upS[:, int(round(xv))])[0] < yv - 1])
                 else None)
                for xv, yv in Cd]
            dia["clampSeat"] = {
                "gapCentreY": round(gc, 1), "movedPx": round(dy0, 1),
                "rule": "the legs sit at the centre of the gap the "
                        "raised lip opened; measured on the finished "
                        "casing masks, not the painted ones"}
            print("  diaphragm: legs seated in the clamp gap, %+.1f px "
                  "(gap centre y %.1f)" % (dy0, gc))

    # ---- grammar 4b: hardware keeps its painted outline ----
    hard = []
    for nm in ("seat", "adjuster", "connector", "scale", "disk"):
        k = KEY[nm]
        p = next((q for q in ref["parts"] if q["key"] == k), None)
        if p:
            hard.append({"key": k, "name": p["name"], "bbox": p["bbox"],
                         "px": p["px"]})
    out["declared"]["exactPaintedGeometry"] = hard

    # ---- grammar 4c: 657 PARTS, PLACED ----
    # Franz, 2026-10-18: "you haven't taken the 657 spring adjuster
    # 'part' and put it in the 667. Same with the Spring seat 'part'.
    # These are parts and can be reused, don't you see."
    #
    # They are, and now they are. These come from the shared parts
    # library -- the 657's APPROVED REFINED geometry, the same paths its
    # own model draws -- not from re-tracing its mask, which is what the
    # first version did and which threw away the refinement that made
    # the part good in the first place.
    #
    # Shape from the 657; size and position from the 667's own painted
    # part. That is rule zero applied to geometry: the grammar (the
    # shape) transfers, the dimensions do not.
    # UNIFORM SCALE, NOT A STRETCH. Franz, 2026-10-18: "I want those
    # parts to be the same, just sized appropriately too."
    #
    # Fitting a part's bounding box to the target's box stretches it,
    # and a stretched part is a different part. The 657's adjuster is
    # 144 x 320; the 667's painted box is 118 x 160, so a box fit gave
    # 82% of the width and HALF the height -- 1.64x distortion, a squat
    # thing wearing the adjuster's outline. Its proportions are real
    # geometry: thread lead, hex across the flats, sleeve wall.
    #
    # So both axes scale by the WIDTH ratio -- width is what the stem
    # sets -- and the length goes where it goes. For the adjuster that
    # is 118 x 263 from the seat down to y 1460, and the stem connector
    # starts at 1458: it lands flush on the part below it, which is
    # where an adjuster ends. That agreement is the check.
    #
    # The seat needs no such help (its two ratios already agree to 1%),
    # but it is fitted the same way so neither can silently drift.
    for nm, k657, kk in (("spring adjuster", "spring-adjustor", 74),
                         ("spring seat", "spring-seat", 19)):
        tgt = sym.get(kk)
        m = load(kk)
        if not tgt or m is None:
            print("  %s: no symmetrised target, skipped" % nm)
            continue
        box = tgt["bbox"]
        cx, top = gax, box[1]
        if kk == 19:
            t = tiers(m, 3)
            # THE TIERS MUST SPAN THE WHOLE PART. tiers() groups rows by
            # width and keeps the three largest groups, so the rows
            # where one tier transitions into the next are dropped --
            # the three heights summed to 79 against a painted 90. The
            # transition rows belong to the tiers either side of them,
            # so the shortfall is shared out in proportion.
            want = box[3] - box[1] + 1
            have = sum(h for _w, h in t)
            if have and want > have:
                k2 = want / float(have)
                t = [(w, int(round(h * k2))) for w, h in t]
                t[-1] = (t[-1][0], t[-1][1] + want - sum(h for _w, h in t))
            dd = partlib.spring_seat(cx, top, t[0], t[1], t[2])
            dims = {"boss": t[0], "flange": t[1], "hub": t[2]}
        else:
            a657 = partlib.REF_657["adjuster"]
            prof_f = a657["flats"]   # (w, h) on the 657
            rodw = max(w for _y, _a, _b, w in width_profile(m))
            # THE FLATS ARE INSIDE THE PAINTED EXTENT, NOT BELOW IT.
            # Franz, 2026-10-18: "The spring adjuster seems too long
            # compared to the paint." It was -- 208 px against 161. The
            # rod was given the FULL painted height and the wrench
            # flats then appended underneath, so the part ran 46 px
            # past where the painting ends. The painted box covers the
            # whole adjuster, flats included, so the rod gets what is
            # left after the flats.
            # SAME BASIS AS partlib. spring_adjuster() derives the
            # flats from the ROD width (the 657's 48/118), so deriving
            # them here from the flats' own width (48/140) left a 7 px
            # disagreement -- and the part overshot by exactly that.
            flats_h = rodw * (prof_f[1] / float(a657["rod"][0]))
            rodl = (box[3] - box[1]) - flats_h
            dd = partlib.spring_adjuster(cx, top, (rodw, rodl))
            dims = {"rod": [rodw, round(rodl, 1)],
                    "flatsPx": round(flats_h, 1),
                    "flatsFrom657Proportion": list(a657["flats"])}
        out["declared"].setdefault("partsFrom657", {})[str(kk)] = {
            "part": k657, "fromModel": "fisher-657",
            "construction": "parametric", "dstBox": box, "dims": dims,
            "ref657": {k: list(v) for k, v in partlib.REF_657[
                "seat" if kk == 19 else "adjuster"].items()},
            "d": dd,
            "rule": "the 657's FINAL form is a parametric construction "
                    "generated in its build, NOT the traced contour in "
                    "refined2-parts.js -- so it is reused by generating "
                    "the same construction at dimensions measured on "
                    "the 667's own mask (Franz, 2026-10-18)"}
        print("  657 part '%s' -> %s, parametric, %s"
              % (k657, nm, dims))

    # ---- grammar 4d: THE HEX NUTS, GENERATED ----
    # Franz, 2026-10-18: "I'm concerned you haven't been creating
    # parametrically. Wouldn't that have been obvious to do?"
    #
    # For a hex nut it would. Traced, it is a featureless rounded box,
    # because the painter fills the nut as one region and its internal
    # division lines go with the leader lines. The source shows three
    # faces across corners -- measured on this very drawing at the lower
    # nut: 14 | 26 | 15 on a 58-wide body, against the 25|50|25 a regular
    # hexagon projects. So the structure is in the figure AND follows
    # from the geometry; generating it restores what the trace lost
    # rather than inventing anything.
    # ONE MASK CAN HOLD SEVERAL NUTS. Key 14 is the casing nuts -- a
    # row of them -- and measured as a single part it came out 898 px
    # wide. Each connected component is its own nut, and each gets its
    # own centre, because only the two on the stem sit on the axis.
    # ---- PAIR THE CLAMP HARDWARE ABOUT THE AXIS ----
    # Franz, 2026-10-18: "The hex screws and nuts on the clamp are off
    # and colliding. the hex heads in the lower chamber are also not
    # symmetrical."
    #
    # Measured, they are: the two clamp nuts sit 433.9 and 427.0 from
    # the axis and 10.2 px apart vertically; the bolt heads likewise.
    # These are the SAME fastener on opposite sides of a turned joint,
    # so each pair gets the mean distance and the mean height. The
    # drawing's own skew is what put them apart, and it is drafting
    # tolerance, not design.
    def pair_about_axis(items):
        """items: [(cx, cy, w, h, tag)] -> same, paired and averaged."""
        left = [q for q in items if q[0] < gax]
        right = [q for q in items if q[0] >= gax]
        out_i, used = [], set()
        for a in left:
            best, bd = None, 1e9
            for j, b in enumerate(right):
                if j in used:
                    continue
                dd = (abs(abs(a[0] - gax) - abs(b[0] - gax))
                      + abs(a[1] - b[1]))
                if dd < bd:
                    best, bd = j, dd
            if best is not None and bd < 60:
                b = right[best]
                used.add(best)
                r = (abs(a[0] - gax) + abs(b[0] - gax)) / 2.0
                cy = (a[1] + b[1]) / 2.0
                w = int(round((a[2] + b[2]) / 2.0))
                h = int(round((a[3] + b[3]) / 2.0))
                out_i.append((gax - r, cy, w, h, a[4]))
                out_i.append((gax + r, cy, w, h, b[4]))
            else:
                out_i.append(a)
        for j, b in enumerate(right):
            if j not in used:
                out_i.append(b)
        return out_i

    nuts = {}
    jobs = []
    for kk in HEX_NUT_KEYS:
        m0 = load(kk)
        if m0 is None:
            continue
        nlab, lab, st, cen = cv2.connectedComponentsWithStats(
            m0.astype(np.uint8))
        raw = [(float(cen[i][0]), float(cen[i][1]), st[i][2], st[i][3], i)
               for i in range(1, nlab) if st[i][4] >= 150
               and not (kk == KEY_CAPSCREW
                        and abs(cen[i][0] - gax) <= CAPSCREW_R)]
        for cx_, cy_, w_, h_, i in pair_about_axis(raw):
            jobs.append((kk, i, (lab == i), cx_, cy_, w_, h_))
    for kk, idx, m, ccx, ccy, pw, ph in jobs:
        prof = width_profile(m)
        if len(prof) < 6:
            continue
        wmax = max(w for _y, _a, _b, w in prof)
        full = [y for y, _a, _b, w in prof if w >= wmax - 2]
        top, bot = min(full), max(full)
        # the chamfer is the run at each end that is narrower than the
        # body -- what the trace rounds off into a radius
        ch = max(1.0, (full[0] - prof[0][0] + prof[-1][0] - full[-1]) / 2.0)
        # on the axis if it is a stem nut, on its own centre otherwise
        cx = gax if abs(ccx - gax) <= 40 else round(ccx, 1)
        # paired height too -- the skew moved these vertically as well
        h = bot - top + 1 + 2 * ch
        top = ccy - h / 2.0 + ch
        if kk == KEY_CAPSCREW and top < 400:
            # THE HEAD SITS ON THE LIP, SO IT RIDES WITH IT. Raising the
            # upper lip 11 px left the clamp heads where they were, and
            # the lip rose straight through them -- Franz: "the
            # fasteners on the clamp are now colliding with the lip."
            # The nuts underneath the LOWER lip do not move, because
            # that lip did not.
            top -= LIP_LIFT
        nuts["%d-%d" % (kk, idx)] = {
            "key": kk, "cx": cx, "top": top - ch, "w": wmax, "h": h,
            "chamferPx": round(ch, 1),
            "d": partlib.hex_nut(cx, top - ch, wmax, h, ch),
            "faces": [[round(v, 1) for v in f]
                      for f in partlib.hex_nut_faces(cx, top - ch,
                                                     wmax, h)],
            "vside": kk in VSIDE_NUT_KEYS,
            "rule": "hex nut across corners: 25|50|25 faces, chamfered "
                    "ends. Measured on this figure as 14|26|15 of 58, "
                    "which is that within a pixel"}
        print("  hex nut %d-%d: %d x %.0f at cx %.1f, chamfer %.1f"
              % (kk, idx, wmax, h, cx, ch))
    if nuts:
        out["declared"]["hexNuts"] = nuts

    # ---- SEAT THE CLAMP FASTENERS ON THE FINISHED LIPS ----
    # Franz, 2026-10-18: "the hex bolts on the casing lips are still not
    # on top of the lip." They were not: the head ran y 288..304 against
    # a lip top of 299, so 5 px of it sat inside the casting. Shifting
    # them with the raised lip kept that overlap, because the overlap
    # predated the lift.
    #
    # A bolt head bears ON what it clamps, so the head's BOTTOM goes to
    # the upper lip's TOP and the nut's TOP to the lower lip's BOTTOM,
    # each read at that fastener's own x.
    #
    # RUNS HERE, after the casings are finished. Measuring the PAINTED
    # casing seats them on the pre-lift lip -- the same stale-input
    # mistake the diaphragm legs made one stage down.
    nuts_d = out["declared"].get("hexNuts") or {}
    upF = cv2.imread(os.path.join(PARTS, "sym-001.png"),
                     cv2.IMREAD_GRAYSCALE)
    loF = cv2.imread(os.path.join(PARTS, "sym-064.png"),
                     cv2.IMREAD_GRAYSCALE)
    moved = 0
    for kname, v in nuts_d.items():
        if v["top"] >= 400:
            continue
        head = v["key"] == KEY_CAPSCREW
        mF = upF if head else loF
        if mF is None:
            continue
        col = np.nonzero(mF[:, int(round(v["cx"]))])[0]
        col = col[(col > 280) & (col < 400)]
        if not len(col):
            continue
        newtop = (int(col.min()) - v["h"]) if head else int(col.max()) + 1
        if abs(newtop - v["top"]) > 0.5:
            v["top"] = newtop
            v["seatedOn"] = ("upper lip top" if head
                             else "lower lip bottom")
            v["d"] = partlib.hex_nut(v["cx"], newtop, v["w"], v["h"],
                                     v["chamferPx"])
            v["faces"] = [[round(q, 1) for q in f] for f in
                          partlib.hex_nut_faces(v["cx"], newtop,
                                                v["w"], v["h"])]
            moved += 1
    if moved:
        print("  clamp fasteners: %d seated on the finished lip faces"
              % moved)


    # ---- grammar 4e: THE SEALS, GENERATED AS A PAIR ----
    # Franz, 2026-10-18: "Check the source for the o-rings and gasket
    # too." Checked, and the obvious answer was wrong.
    #
    # The source draws all six -- two upper O-rings, two gasket, two
    # lower O-rings -- as SOLID FILLED rounded rectangles about
    # 10 x 13.5 px, fill ratio 0.90-0.96 of the bounding box. A circle
    # or ellipse fills pi/4 = 0.785, so these are not round sections and
    # an "obvious" O-ring circle would have been an invention.
    #
    # They are also solid BLACK in the figure, which is the section
    # convention for a non-metallic seal. Rendering them in the hardware
    # grey made them read as metal chips set into the brass bushing.
    #
    # A section cuts a ring twice, so each seal is a PAIR: identical
    # size, mirrored about the axis. One median size for all six is what
    # the drawing means; six slightly different traced blobs is only
    # what the painting happened to produce.
    seals, boxes = {}, []
    for kk in SEAL_KEYS:
        m0 = load(kk)
        if m0 is None:
            continue
        nlab, lab, st, cen = cv2.connectedComponentsWithStats(
            m0.astype(np.uint8))
        for i in range(1, nlab):
            x, y, w, h, a = st[i]
            if a < 40:
                continue
            boxes.append((kk, i, w, h, float(cen[i][0]), float(cen[i][1])))
    if boxes:
        mw = float(np.median([b[2] for b in boxes]))
        mh = float(np.median([b[3] for b in boxes]))
        for kk, i, w, h, ccx, ccy in boxes:
            # mirror the centre onto the axis-symmetric position
            dx = abs(ccx - gax)
            cx = gax + (dx if ccx >= gax else -dx)
            seals["%d-%d" % (kk, i)] = {
                "key": kk, "cx": round(cx, 1), "cy": round(ccy, 1),
                "w": mw, "h": mh, "paintedWH": [int(w), int(h)],
                "d": partlib.seal(cx, ccy, mw, mh)}
        out["declared"]["seals"] = {
            "parts": seals, "medianWH": [mw, mh],
            "rule": "solid rounded rectangles, one median size for all, "
                    "paired about the axis. Measured fill ratio in the "
                    "source is 0.90-0.96, so NOT circles (pi/4=0.785)"}
        print("  seals: %d generated, median %.0f x %.0f px"
              % (len(seals), mw, mh))

    # ---- grammar 3e: THE OVER-STROKE STOP ----
    # The 657's coupling stage: "coupled, the plug seats at exactly
    # rated travel; off the valve, over-stroke ends at the measured
    # plate-on-casing stop."
    #
    # THE 667 RETRACTS, so its over-stroke runs UP and the stop is the
    # upper diaphragm plate meeting the upper casing's inner face --
    # not the lower pair. Measured across the plate's span: 159 px of
    # clearance against 114 px of rated travel.
    sm4 = sym.get(4)
    upm2 = load(1)
    ts2 = out["declared"].get("travelScale")
    if sm4 and upm2 is not None and ts2:
        # WHICHEVER MOVING PART ARRIVES FIRST STOPS IT. Franz, 2026-10-19:
        # "the stem cap screw is not being stopped by the upper casing,
        # it's colliding through." It was: this measured the upper
        # diaphragm plate alone, but the cap screw head stands 44 px
        # PROUD of that plate, so it reaches the casing first. Measured:
        # 119 px of head clearance against the plate's 160. Taking the
        # plate's number let the stem travel 41 px past the screw's own
        # contact, and the screw drew straight through the casing.
        #
        # So measure every part that rides up into the upper casing and
        # take the minimum. Each candidate is (x0, x1, top, name).
        riders = [(sm4["bbox"][0] + 40, sm4["bbox"][2] - 40,
                   sm4["bbox"][1], "upper diaphragm plate")]
        csm2 = out["declared"].get("capScrewMoving")
        if csm2:
            hw2 = csm2["head"][0]
            riders.append((csm2["cx"] - hw2 / 2.0, csm2["cx"] + hw2 / 2.0,
                           csm2["top"], "stem cap screw head"))
        stops = []
        for x0r, x1r, ytop, nm in riders:
            gaps2 = []
            for xg in range(int(x0r) + 4, int(x1r) - 4, 4):
                col = np.nonzero(upm2[:, xg])[0]
                above = col[col < ytop]
                if len(above):
                    gaps2.append(ytop - int(above.max()))
            if gaps2:
                stops.append((int(min(gaps2)), nm))
        if stops:
            stops.sort()
            clear, who = stops[0]
            out["declared"]["overStroke"] = {
                "clearancePx": clear,
                "stoppedBy": who,
                "allClearances": {n: c for c, n in stops},
                "ratedTravelPx": ts2["ratedTravelPx"],
                "pctOfRated": round(100.0 * clear / ts2["ratedTravelPx"]),
                "rule": "uncoupled there is no plug to seat, so the stem "
                        "runs on until the first moving part meets the "
                        "upper casing. Measured over every rider, not "
                        "assumed to be the plate -- the cap screw head "
                        "stands proud of it and arrives first"}
            print("  over-stroke: %d px = %d%% of rated travel, stopped "
                  "by the %s" % (clear,
                                 round(100.0 * clear / ts2["ratedTravelPx"]),
                                 who))
            for c, n in stops[1:]:
                print("      (%s would allow %d px)" % (n, c))

    # ---- grammar 5: THE NAMEPLATE ----
    # Franz supplied the actual 667 nameplate, 2026-10-18. This is the
    # first CALIBRATION data the model has had: everything before it was
    # geometry off the drawing plus the IOM's size table.
    #
    #   ACTUATOR / Fisher Controls      TYPE        667
    #   SERIAL NO  XXXXXXXXX            BENCH SET   7-15
    #   SIZE       30                   PRESS UNITS PSI
    #   TRAVEL     3/4 Inch             OPER RANGE  0-18
    #
    # TRAVEL 3/4 in and SIZE 30 agree with the IOM table the model
    # already carries, which is the check that this plate belongs to
    # this actuator.
    #
    # BENCH SET 7-15 is what makes a pressure gauge possible at all: the
    # spring starts to move at 7 psi and reaches rated travel at 15, so
    # travel follows from pressure instead of being the input. The 657
    # works the same way and that is why its gauge reads psig.
    out["declared"]["nameplate"] = {
        "source": "Fisher 667 actuator nameplate, supplied by Franz "
                  "2026-10-18",
        "type": "667", "size": "30", "travel": "3/4 Inch",
        "pressUnits": "PSI", "benchSet": [7, 15], "operRange": [0, 18],
        "maker": "Fisher Controls",
        "agreesWithIOM": {"travelIn": 0.75, "size": "30"},
        "rule": "bench set is the spring's own range: below 7 psi "
                "nothing moves, at 15 psi the stem is at rated travel. "
                "Only size 30's plate is held -- other sizes are not "
                "assumed"}
    print("  nameplate: type 667 size 30, bench set %d-%d %s, "
          "oper range %d-%d" % (7, 15, "PSI", 0, 18))

    # ---- what the gate still has to decide ----
    # THE ACTION, FROM THE IOM ITSELF. Franz, 2026-10-18: the pressure
    # connection is below the upper diaphragm plate and diaphragm, so air
    # drives the plate UP and the spring compresses upward. The IOM says
    # the same on this very drawing (50A8379-C, the bench-set figure):
    # "THE UPPER PSIG LOADING PRESSURE RETRACTS ACTUATOR STEM."
    out["action"] = {
        "loadingPressure": "below the diaphragm",
        "stemUnderPressure": "retracts (up)",
        "springCompresses": "upward, against a seat carried by the stem",
        "source": "D100310X012, bench-set figure on drawing 50A8379-C: "
                  "“the upper psig loading pressure retracts actuator "
                  "stem”",
        "ridesWithStem": "the lower spring seat and the spring adjuster "
                         "are carried on the stem -- turning the adjuster "
                         "moves the seat along it, which is what sets "
                         "preload. The spring's upper abutment is fixed.",
    }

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
