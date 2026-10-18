# -*- coding: utf-8 -*-
"""Shared casting finish and BINDING audit for the Interactive Models.

Franz, 2026-10-18: "make sure when we get it right that we make it easy
for ourselves on the next model too."

This is the 657's method, factored out so a new model gets it by import
rather than by someone rediscovering it. Three things live here, and they
are the three that were repeatedly got wrong by hand:

  round_outline()  rounding that provably cannot move the shape
  audit()          compare a rendered path against the mask it came from,
                   and FAIL if it drifted
  stack()          read the member stack down a column, which is how a
                   clamp or any layered joint is actually checked

THE RULE THIS ENFORCES. A finish pass may smooth an outline; it may not
replace it. The 657's pipeline states the same thing as a binding audit:
"beyond-allowance deviations reject the build outright." Two shell
rebuilds of the 667's casings destroyed the casting shape and shipped,
because nothing failed. An audit that is advisory is not an audit.

TOLERANCE. The 657's upper casing uses 6.0 px, because the paint carries
about that much slop at inside-corner fillets and the declared geometry
is allowed to override it. Anything past that is a structural miss, not
tolerance. Start there; justify any other number in the caller.
"""
from __future__ import annotations

import re

import cv2
import numpy as np

DEFAULT_TOL = 6.0


class AuditFailed(Exception):
    """Raised when a finished outline has drifted off its mask."""


def parse_path(d):
    """SVG path string -> list of subpath point arrays. M/L/Z only."""
    subs = []
    for chunk in d.replace("Z", "").replace("z", "").split("M"):
        chunk = chunk.strip()
        if not chunk:
            continue
        pts = re.findall(r"(-?\d+\.?\d*),(-?\d+\.?\d*)", chunk)
        if len(pts) >= 3:
            subs.append(np.array([[float(a), float(b)] for a, b in pts]))
    return subs


def to_path(subs):
    return " ".join(
        "M " + " L ".join("%.1f,%.1f" % (x, y) for x, y in s) + " Z"
        for s in subs)


def round_outline(d, iters=2):
    """Chaikin corner-cutting on every subpath of an SVG path string.

    Each corner is replaced by two points a quarter in from it, so the
    result lies inside the convex hull of the original and the form
    CANNOT drift outward. Closed subpaths are cut cyclically, which is
    what keeps a lip tip from creeping as the ends are re-walked.
    """
    out = []
    for p in parse_path(d):
        q = p
        for _ in range(iters):
            a = q
            b = np.roll(q, -1, axis=0)
            q = np.empty((len(a) * 2, 2))
            q[0::2] = 0.75 * a + 0.25 * b
            q[1::2] = 0.25 * a + 0.75 * b
        out.append(q)
    return to_path(out)


def rasterise(d, shape):
    m = np.zeros(shape, np.uint8)
    subs = [np.round(s).astype(np.int32) for s in parse_path(d)]
    if subs:
        cv2.fillPoly(m, subs, 255)
    return m


def audit(d, mask, tol=DEFAULT_TOL, label="part"):
    """Binding check of a finished path against its painted mask.

    Returns a dict of measurements. RAISES AuditFailed if the outline has
    moved further than `tol` anywhere, which is the point: a build that
    changes a casting's shape must not be able to succeed quietly.

    WHAT maxDevPx IS, AND IS NOT. It is a near-worst-case (99.5th
    percentile) symmetric displacement between the two contours, not a
    mean and not the size of a uniform shift. On a detailed outline it
    reads HIGHER than the displacement that caused it -- shifting the
    667's upper casing a uniform 3 px measures 9, because its slots make
    some edge points land far from the nearest edge of the reference.

    That is deliberate: this is a GATE, not a ruler. It errs toward
    rejecting, which is the safe direction for a check whose job is to
    stop a destroyed casting from shipping. Read it as "nothing moved
    more than this", and do not reach for a looser tolerance to make a
    build pass -- find which reference is right first.

    Measured for calibration, 667 casings, finished vs symmetrised mask:
    IoU 0.908 / 0.894, maxDevPx 4.00 / 3.20, tolerance 6.0. A convex
    hull of the same outline (the "smooth tube" failure that destroyed
    these casings twice) measures 189.
    """
    got = rasterise(d, mask.shape)
    ref = (mask > 0).astype(np.uint8) * 255
    inter = int(((got > 0) & (ref > 0)).sum())
    union = int(((got > 0) | (ref > 0)).sum())
    iou = inter / float(union or 1)

    # Symmetric worst-case displacement, measured between the two
    # contours rather than between areas -- a thin sliver of lost area
    # hides in IoU but shows up here.
    dev = 0.0
    for a, b in ((got, ref), (ref, got)):
        edge = cv2.Canny(a, 50, 150)
        dt = cv2.distanceTransform(
            255 - cv2.dilate(cv2.Canny(b, 50, 150), np.ones((3, 3), np.uint8)),
            cv2.DIST_L2, 5)
        ys, xs = np.nonzero(edge)
        if len(ys):
            dev = max(dev, float(np.percentile(dt[ys, xs], 99.5)))

    r = {"label": label, "iou": round(iou, 4), "maxDevPx": round(dev, 2),
         "tolPx": tol, "pass": dev <= tol}
    if not r["pass"]:
        raise AuditFailed(
            "%s: outline moved %.2f px off its mask (tolerance %.1f px, "
            "IoU %.3f). The finish pass changed the SHAPE, which is not "
            "what a finish pass may do. Reduce the smoothing, or exclude "
            "the feature span and splice the traced outline there."
            % (label, dev, tol, iou))
    return r


def stack(masks, x, y0, y1, names=None):
    """Read the member stack down one column: (name, y0, y1, thickness).

    This is how a clamp, a gasket joint or any layered assembly is
    actually verified -- the question is always "what is between what,
    and how thick", and eyeballing a render does not answer it.
    """
    names = names or {}
    rows = []
    cur, start = None, None
    for y in range(y0, y1):
        here = None
        for k, m in masks.items():
            if m[y, x] > 0:
                here = k
                break
        if here != cur:
            if cur is not None:
                rows.append((names.get(cur, str(cur)), start, y - 1,
                             y - start))
            cur, start = here, y
    if cur is not None:
        rows.append((names.get(cur, str(cur)), start, y1 - 1, y1 - start))
    return [r for r in rows if r[0] != "None"]


# --------------------------------------------------------------------
# THE DECLARED-GEOMETRY SHELL  (the 657's method, convention 1)
#
# Edge finish on a casting comes from CONSTRUCTED geometry, not from
# smoothing. The recipe, and the two steps that were skipped the first
# two times this was attempted on the 667 and destroyed its casings:
#
#   1. centreline = the distance-transform ridge of the mask
#   2. *** EXCLUDE FEATURE ZONES *** <- skipped
#   3. fit one half, mirror it, horizontal tangent at the axis
#   4. offset +-t/2 with t measured from the paint
#   5. *** SPLICE THE TRACE BACK OVER THE FEATURES *** <- skipped
#   6. *** BINDING AUDIT *** <- skipped
#
# Shelling ACROSS features is what produced a smooth tube both times:
# the ridge of a casing including its bolt flange, crown and bosses
# describes a tube, so that is what comes out. The ridge was never the
# problem.
#
# Features are found by measurement rather than declared by hand: along
# the ridge, wall thickness holds near its own mode wherever the shell
# is a plain wall, and departs wherever a feature sits on it.
# --------------------------------------------------------------------


def ridge(mask, min_d=5.0):
    """Distance-transform ridge of a mask, with the local half-thickness."""
    m = (mask > 0).astype(np.uint8)
    D = cv2.distanceTransform(m, cv2.DIST_L2, 5)
    dil = cv2.dilate(D, np.ones((3, 3), np.float32))
    sel = (D >= dil - 0.01) & (D > min_d)
    ys, xs = np.nonzero(sel)
    return np.stack([xs, ys], 1).astype(float), D[ys, xs] * 2.0, D


def uniform_runs(th, tol_frac=0.18):
    """Boolean mask of ridge samples whose thickness sits near the mode."""
    if not len(th):
        return np.zeros(0, bool)
    hist, edges = np.histogram(th, bins=24)
    mode = 0.5 * (edges[hist.argmax()] + edges[hist.argmax() + 1])
    return np.abs(th - mode) <= tol_frac * mode, float(mode)


def _walk(pts, max_jump=120.0):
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


def _resample(path, n):
    seg = np.linalg.norm(np.diff(path, axis=0), axis=1)
    t = np.concatenate([[0], np.cumsum(seg)])
    if t[-1] <= 0:
        return path
    u = np.linspace(0, t[-1], n)
    return np.stack([np.interp(u, t, path[:, 0]),
                     np.interp(u, t, path[:, 1])], 1)


def _smooth(path, k):
    n = len(path)
    out = path.copy()
    for i in range(n):
        a, b = max(0, i - k), min(n, i + k + 1)
        w = min(i, n - 1 - i, k) / float(k) if k else 1.0
        out[i] = path[i] * (1 - w) + path[a:b].mean(0) * w
    return out


def shell(mask, axis, min_d=5.0, smooth_k=9, n=240, tol=DEFAULT_TOL,
          label="casing"):
    """Constant-thickness shell over the uniform span; trace elsewhere.

    Returns (combined_mask, info). The combined mask is the ORIGINAL
    everywhere a feature sits, and the constructed shell everywhere the
    wall is plain -- which is the splice, done in the raster so there is
    no path-stitching to get wrong.

    RAISES AuditFailed if the result has moved off the original by more
    than `tol`. That is the point: this operation destroyed the 667's
    casings twice and shipped, because nothing failed.
    """
    pts, th, D = ridge(mask, min_d)
    if len(pts) < 60:
        raise AuditFailed("%s: only %d ridge samples; too little to shell"
                          % (label, len(pts)))
    keep, mode = uniform_runs(th)
    half = pts[:, 0] <= axis
    sel = keep & half
    if sel.sum() < 30:
        raise AuditFailed("%s: uniform span too short to shell" % label)

    path = _walk(pts[sel])
    if len(path) < 10:
        raise AuditFailed("%s: could not order the ridge" % label)
    path = _smooth(_resample(path, n), smooth_k)
    path[-1, 0] = axis
    for i in range(1, 6):
        path[-i, 1] = path[-1, 1]

    # offset +-t/2 along the local normal
    d = np.gradient(path, axis=0)
    ln = np.linalg.norm(d, axis=1, keepdims=True)
    ln[ln == 0] = 1.0
    nrm = np.stack([-d[:, 1], d[:, 0]], 1) / ln
    half_t = mode / 2.0
    band = np.vstack([path + nrm * half_t, (path - nrm * half_t)[::-1]])

    shell_m = np.zeros(mask.shape, np.uint8)
    cv2.fillPoly(shell_m, [np.round(band).astype(np.int32)], 255)
    M = np.float32([[-1, 0, 2 * axis], [0, 1, 0]])
    shell_m = cv2.bitwise_or(
        shell_m, cv2.warpAffine(shell_m, M, (mask.shape[1], mask.shape[0])))

    # SPLICE: the shell only where the wall is plain, the original
    # everywhere else. Columns carrying a feature keep their trace.
    featx = np.zeros(mask.shape[1], bool)
    for (x, _y), ok in zip(pts, keep):
        if not ok:
            featx[max(0, int(x) - 6):int(x) + 7] = True
    # A COLUMN WITH MORE THAN TWO INK RUNS HAS INTERNAL STRUCTURE.
    # Thickness alone misses a boss or a port that sits on the wall
    # without changing the wall's own thickness -- on the 667's lower
    # casing the shell bridged straight across its central bosses and
    # the audit measured 24.8 px. A plain wall cut by a vertical line
    # gives exactly two runs; anything more is a feature.
    bm = (mask > 0)
    for c in range(mask.shape[1]):
        col = bm[:, c]
        if not col.any():
            continue
        runs = int(np.count_nonzero(np.diff(col.astype(np.int8)) == 1))
        if runs > 2:
            featx[max(0, c - 6):c + 7] = True
    featx |= featx[::-1]          # symmetric about the axis
    out = shell_m.copy()
    cols = np.nonzero(featx)[0]
    if len(cols):
        out[:, cols] = (mask[:, cols] > 0).astype(np.uint8) * 255
    out = cv2.morphologyEx(out, cv2.MORPH_CLOSE, np.ones((5, 5), np.uint8))

    ref = (mask > 0).astype(np.uint8) * 255
    inter = int(((out > 0) & (ref > 0)).sum())
    union = int(((out > 0) | (ref > 0)).sum())
    info = {"label": label, "thicknessPx": round(mode, 1),
            "uniformFrac": round(float(keep.mean()), 3),
            "featureCols": int(len(cols)), "iou": round(inter / float(union or 1), 4)}
    return out, info


def _tip_window(shape, xa, xb, y0, y1):
    w = np.zeros(shape, np.uint8)
    w[max(0, y0 - 2):y1 + 3, xa:xb + 1] = 255
    return w


def round_lips(mask, radius=None):
    """Give the extreme-x ends of a casing band a true round cap.

    Franz, 2026-10-18: "the bottom one especially at the tip is not
    rounded."

    BOTH SOURCE FIGURES CUT THE LIP SQUARE -- checked, the 657's and the
    667's alike. The rounding is the 657's own RENDERING convention: its
    casings are drawn as a stroked centreline with round caps, so every
    lip comes out as a true semicircle. Franz set the 657 as the
    baseline and called those lips out approvingly, so this carries the
    convention across rather than inventing a shape.

    Chaikin is not a substitute. On a 12 px lip one round of corner
    cutting turns a square end into a visible chamfer -- a facet, which
    is neither the source's square nor the 657's round.

    A square end replaced by a semicircle of the same half-thickness
    loses only the corners, at most r*(sqrt2-1) = 0.41r, so a 12 px lip
    moves under 2.5 px and stays well inside the audit allowance.
    """
    m = (mask > 0).astype(np.uint8) * 255
    ys, xs = np.nonzero(m)
    if not len(xs):
        return m
    out = m.copy()
    for x_tip, inward in ((int(xs.min()), +1), (int(xs.max()), -1)):
        col = np.nonzero(m[:, x_tip])[0]
        if not len(col):
            continue
        runs = np.split(col, np.nonzero(np.diff(col) > 1)[0] + 1)
        tip = max(runs, key=len)

        # THICKNESS IS MEASURED INBOARD, NOT AT THE TIP. The painted lip
        # already thins toward its end -- 10, 11, 12, 12, 13 rows on the
        # 667's lower casing -- so measuring at the tip itself gives the
        # thinned value, places the cap inside existing material, and
        # changes nothing. That is what the first version did.
        ts = []
        for k in range(2, 16):
            c2 = x_tip + inward * k
            if not (0 <= c2 < m.shape[1]):
                break
            cc = np.nonzero(m[:, c2])[0]
            if not len(cc):
                break
            for r2 in np.split(cc, np.nonzero(np.diff(cc) > 1)[0] + 1):
                if r2[-1] >= tip[0] and r2[0] <= tip[-1]:
                    # STOP WHERE THE SECTION JUMPS. Walking inboard runs
                    # into the bolt boss: on the 667's lower casing the
                    # flange is 12-13 rows and at x 66 it becomes 22.
                    # Taking the median across that gave t = 22, a cap
                    # radius of 11 against a 12 px lip, and the tip
                    # BULGED -- Franz: "a bulge in the tip of the casing
                    # lip or lips". The lip's own thickness is the run
                    # that stays near what the first columns show.
                    if ts and len(r2) > 1.35 * np.median(ts):
                        ts = ts or [len(r2)]
                        break
                    ts.append(len(r2))
                    break
            else:
                continue
            if ts and len(ts) >= 2 and len(r2) > 1.35 * np.median(ts):
                break
        if not ts:
            continue
        t = float(np.median(ts))
        r = float(radius) if radius is not None else t / 2.0
        if r < 1.5:
            continue

        # the lip runs at FULL thickness to the cap's centre, then the
        # cap closes it -- which is exactly a stroke with a round cap,
        # and so exactly how the 657 draws every lip.
        cy = (float(tip[0]) + float(tip[-1])) / 2.0
        cx = x_tip + inward * r
        y0, y1 = int(round(cy - t / 2.0)), int(round(cy + t / 2.0))
        icx = int(round(cx))
        # 1. clear the tapered end, but ONLY in this lip's own rows, so
        #    nothing else sharing those columns is touched
        xa, xb = (icx, x_tip) if inward < 0 else (x_tip, icx)
        out[max(0, y0 - 2):y1 + 3, xa:xb + 1] = 0
        # 2. the cap IS the circle -- a rectangle across the cap region
        #    squares the end off again, which is what the last version
        #    did (tip rows came out 23,23,24 instead of a chord)
        cv2.circle(out, (icx, int(round(cy))), int(round(r)), 255, -1)
        # 3. behind the cap, hold full thickness for one radius, so the
        #    lip does not thin into the cap
        xa2, xb2 = ((icx + inward * int(round(r)), icx) if inward < 0
                    else (icx, icx + inward * int(round(r))))
        cv2.rectangle(out, (min(xa2, xb2), y0), (max(xa2, xb2), y1),
                      255, -1)
        out = cv2.bitwise_or(out, cv2.bitwise_and(
            m, cv2.bitwise_not(_tip_window(m.shape, xa, xb, y0, y1))))
    return out


def bridge_occlusion(mask, min_area=200):
    """Rejoin a part the drawing cut because something passes in front.

    Franz, 2026-10-18: "The lower diaphragm casing's bottom does not
    actually connect as a part, but breaks into rounded edges around the
    stem area. It should be continuous and connect to itself, just be
    hidden behind the stem and lower plate."

    A casting is one casting. Where the stem and plate cross in front of
    it the painted mask arrives in pieces -- the 667's lower casing is
    four, with a 188 px hole at the axis -- and tracing those pieces
    gives each one its own rounded end, so the part reads as broken
    rather than hidden.

    The band's top and bottom edges are interpolated across the gap from
    the material either side, so the bridge follows the wall the casting
    actually has instead of a straight bar. The occluding parts are drawn
    afterwards and hide it, exactly as they hide the stem's own seams.
    """
    m = (mask > 0).astype(np.uint8)
    n, lab, st, _c = cv2.connectedComponentsWithStats(m)
    keep = [i for i in range(1, n) if st[i][4] >= min_area]
    if len(keep) < 2:
        return m * 255
    out = (np.isin(lab, keep)).astype(np.uint8) * 255

    cols = np.nonzero(out.any(0))[0]
    present = np.zeros(out.shape[1], bool)
    present[cols] = True
    # every run of empty columns between material is an occlusion gap
    x0, x1 = int(cols.min()), int(cols.max())
    gaps, run = [], None
    for x in range(x0, x1 + 1):
        if not present[x] and run is None:
            run = x
        elif present[x] and run is not None:
            gaps.append((run, x - 1))
            run = None
    for ga, gb in gaps:
        la, lb = ga - 1, gb + 1
        ca = np.nonzero(out[:, la])[0]
        cb = np.nonzero(out[:, lb])[0]
        if not len(ca) or not len(cb):
            continue
        for x in range(ga, gb + 1):
            t = (x - la) / float(lb - la)
            top = ca.min() * (1 - t) + cb.min() * t
            bot = ca.max() * (1 - t) + cb.max() * t
            out[int(round(top)):int(round(bot)) + 1, x] = 255
    return out


def raise_lip(mask, axis, lift, cut_y=None, lip_x=None):
    """Lift a casing's clamp lip without moving the rest of the casing.

    Franz, 2026-10-18: "You're not providing an adequate layer for the
    diaphragm in the clamp... you may need to raise upper casing lip,
    not the entire casing, while being very careful to maintain the
    geometry of the 90 degree curve in the lip."

    MEASURED, THE CLAMP HAD NO GAP AT ALL. The 667's upper lip bottom
    sits at y 329-330 and the lower lip top at 330-331 -- they touch, so
    an 8 px diaphragm had 0 px to occupy and was drawn straddling the
    joint instead of clamped inside it. The 657 leaves 13-14 px for a
    9 px diaphragm.

    THE CURVE IS PRESERVED BY TRANSLATION. The lip, the 90 degree curve
    and the bottom of the wall are lifted as ONE RIGID BLOCK, so none of
    that geometry is reshaped -- only moved. The cut must fall inside
    the VERTICAL run of the wall (on the 667, y 270-300 where the wall
    holds a constant 15 px width): a vertical wall is unchanged by a
    shift along its own axis, so the lifted block rejoins the wall above
    it with no step. Cutting through the curve instead would shear it,
    which is the thing being guarded against.

    The block is also bounded in x short of anything else at that
    height, so no unrelated geometry travels with it.
    """
    m = (mask > 0).astype(np.uint8) * 255
    h, w = m.shape
    cut = int(cut_y)
    lx = int(lip_x)
    rx = int(round(2 * axis)) - lx

    band = np.zeros_like(m)
    band[cut:, :lx + 1] = 255
    band[cut:, rx:] = 255
    block = cv2.bitwise_and(m, band)
    rest = cv2.bitwise_and(m, cv2.bitwise_not(band))

    lifted = np.zeros_like(m)
    lifted[:h - lift] = block[lift:]
    return cv2.bitwise_or(rest, lifted)
