# -*- coding: utf-8 -*-
"""Remove callout leaders using the callouts themselves as the anchor.

    python lab/trials/leaders.py            # both figures, scored

TWO PIECES, EACH VALIDATED SEPARATELY BEFORE BEING JOINED.

1. IDENTIFICATION -- Fletcher & Kasturi text/graphics separation as refined
   by Tombre et al., "Text/Graphics Separation Revisited" (DAS 2002).
   Connected components are split into text and graphics by a threshold
   taken from the image's OWN component-size histogram:

       T1 = n * max(mode, mean) of component bounding-box sizes

   That is the part that was missing. Every earlier attempt here used
   absolute pixel constants, which is exactly why each one worked on one
   figure and destroyed the other -- the 657 page is 926x1098 and the 667
   is 1678x1884, and a constant tuned on one is wrong on the other.

   On the 667 this classifies 81 components as text and 8 as graphics, and
   catches every callout bubble and number, with nothing tuned by hand.

   THE STRUCTURAL MISTAKE IT FIXES. This work began by cropping the
   callout columns away, because `preprocess.py` does. That discarded the
   one unambiguous signal in the drawing and left the question "is this
   line a leader or a part boundary?" to be answered from geometry alone.
   It cannot be: on these figures a leader and a yoke wall are both long,
   both straight, both one pixel wide. A leader is not a shape, it is a
   line ATTACHED TO A CALLOUT, and the callouts have to be in frame.

2. ERASING -- Franz's hand rule: follow the leader in and erase its own
   stroke, stopping only at a real crossing. The crossing test is
   DIRECTIONAL: another line crossing the leader puts ink perpendicular to
   it, while the leader's own stroke stays one or two pixels across
   however far it runs. Local ink density is not a crossing test but a
   crowding test, and it protects a leader running near anything along its
   whole length.
"""
from __future__ import annotations

import os
import sys

import cv2
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

T1_N = 1.5        # Tombre's n in T1 = n * max(mode, mean)
T2 = 20.0         # max bounding-box elongation for a text component
ANCHOR_R = 2.2    # multiples of a callout's radius that count as "attached"
MAX_CROSS = 4     # px: a leader's own stroke, measured crosswise
PROBE = 9         # px: how far either side to look for a crossing
STOP_GAP = 26     # px of blank along the line before the leader is over
OVERSHOOT = 1.15  # how far past the detected segment the walk may go
ALIGN_DEG = 18.0  # local ink direction may differ from the leader by this
COH_MIN = 0.30    # below this the local field has no clear direction
EMPTY_MAX = 0.02  # max local graphics density around a real callout


def text_graphics(ink, n=T1_N, t2=T2):
    """Split into (text, graphics) by the image's own size statistics."""
    nc, lab, st, cen = cv2.connectedComponentsWithStats(ink, 8)
    if nc < 2:
        return np.zeros_like(ink), ink.copy(), []
    w = st[1:, cv2.CC_STAT_WIDTH].astype(float)
    h = st[1:, cv2.CC_STAT_HEIGHT].astype(float)
    bb = np.maximum(w, h)

    hist, edges = np.histogram(bb, bins=60)
    mode = edges[int(np.argmax(hist)) + 1]
    t1 = n * max(mode, bb.mean())

    ratio = np.maximum(w / np.maximum(h, 1), h / np.maximum(w, 1))
    is_text = (bb < t1) & (ratio < t2) & (w < t1) & (h < t1)

    text = np.zeros_like(ink)
    graphics = np.zeros_like(ink)
    cand = []
    for i in range(1, nc):
        if is_text[i - 1]:
            text[lab == i] = 1
            cand.append((cen[i][0], cen[i][1],
                         0.5 * max(w[i - 1], h[i - 1])))
        else:
            graphics[lab == i] = 1

    # A CALLOUT SITS IN WHITE SPACE. Size and shape alone call 113
    # components "text" on the 657, where the figure has about 26
    # callouts -- the surplus is small drawing detail (bolt heads, the
    # indicator scale, hatch fragments), and a line attached to one of
    # those false anchors is a PART CONTOUR, which then gets erased.
    # Callouts live in the margin; drawing detail lives inside the
    # drawing. Local graphics density separates them cleanly: on the 657
    # it keeps 28 of 113, against ~26 real callouts.
    hh, ww = ink.shape
    k = (max(hh, ww) // 14) | 1
    dens = cv2.boxFilter(graphics.astype(np.float32), -1, (k, k),
                         normalize=True)
    vals = []
    for (cx, cy, r) in cand:
        yy = int(min(max(cy, 0), hh - 1))
        xx = int(min(max(cx, 0), ww - 1))
        vals.append(dens[yy, xx])
    anchors = []
    if vals:
        # Split the two populations with Otsu rather than a constant. A
        # fixed 0.02 kept 29 of 113 on the 657 (about right) but only 11
        # of 81 on the 667, whose page is 1678x1884 against 926x1098 --
        # the same absolute-threshold failure that has bitten every stage
        # of this work.
        v = np.asarray(vals, np.float32)
        lo, hi = float(v.min()), float(v.max())
        if hi > lo:
            q = np.clip(((v - lo) / (hi - lo) * 255), 0, 255).astype(np.uint8)
            thr, _ = cv2.threshold(q, 0, 255,
                                   cv2.THRESH_BINARY + cv2.THRESH_OTSU)
            cut = lo + (thr / 255.0) * (hi - lo)
        else:
            cut = hi + 1
        anchors = [c for c, d in zip(cand, vals) if d <= cut]
    return text, graphics, anchors


def _orientation(ink, win=11):
    """Dominant local line direction, and how clear it is."""
    g = ink.astype(np.float32)
    gx = cv2.Sobel(g, cv2.CV_32F, 1, 0, ksize=5)
    gy = cv2.Sobel(g, cv2.CV_32F, 0, 1, ksize=5)
    k = (win | 1, win | 1)
    jxx = cv2.GaussianBlur(gx * gx, k, 0)
    jxy = cv2.GaussianBlur(gx * gy, k, 0)
    jyy = cv2.GaussianBlur(gy * gy, k, 0)
    theta = 0.5 * np.arctan2(2 * jxy, jxx - jyy)      # gradient direction
    coh = np.sqrt((jxx - jyy) ** 2 + 4 * jxy ** 2) / (jxx + jyy + 1e-9)
    return (np.degrees(theta) + 90.0) % 180.0, coh    # the LINE direction


def _cross_runs(ink, pts, nx, ny, probe=PROBE):
    """Contiguous ink run crosswise at each point along a line."""
    h, w = ink.shape
    offs = np.arange(-probe, probe + 1)
    xs = np.rint(pts[:, 0][:, None] + nx * offs[None, :]).astype(np.int32)
    ys = np.rint(pts[:, 1][:, None] + ny * offs[None, :]).astype(np.int32)
    ok = (xs >= 0) & (xs < w) & (ys >= 0) & (ys < h)
    vals = np.zeros(xs.shape, bool)
    vals[ok] = ink[ys[ok], xs[ok]] > 0
    mid = probe
    run = vals[:, mid].astype(np.int32)
    alive = vals[:, mid].copy()
    for d in range(1, probe + 1):
        alive &= vals[:, mid + d]
        run += alive
    alive = vals[:, mid].copy()
    for d in range(1, probe + 1):
        alive &= vals[:, mid - d]
        run += alive
    return run, xs, ys, vals, mid


def erase_leaders(ink, max_cross=MAX_CROSS, probe=PROBE, anchor_r=ANCHOR_R,
                  min_frac=0.03, hough_thresh=14, max_gap=20,
                  stop_gap=STOP_GAP, overshoot=OVERSHOOT,
                  align=ALIGN_DEG, coh_min=COH_MIN):
    """Identify leaders by their callouts, follow each one in, erase it."""
    h, w = ink.shape
    text, graphics, anchors = text_graphics(ink)

    # WHICH WAY IS THIS INK GOING. The crossing test asks only whether
    # there is ink perpendicular to the leader, which is right for a
    # crossing and wrong for anything running ALONGSIDE. Hatching is a
    # field of thin parallel lines, so where a leader lies along the hatch
    # angle the crossing test sees a lone thin stroke and takes the
    # hatching with it. Scored against Franz's own erase of the 667, that
    # was exactly where the damage sat.
    ang, coh = _orientation(graphics)

    lines = cv2.HoughLinesP(graphics * 255, 1, np.pi / 720,
                            threshold=hough_thresh,
                            minLineLength=int(min_frac * max(h, w)),
                            maxLineGap=max_gap)
    remove = np.zeros_like(ink, dtype=bool)
    followed = 0
    if lines is None or not anchors:
        return ink.copy(), {"leaders": 0, "text": int(text.sum()),
                            "anchors": len(anchors), "removed": 0,
                            "removedFrac": 0.0}

    ax = np.array([a[0] for a in anchors])
    ay = np.array([a[1] for a in anchors])
    ar = np.array([max(a[2], 6.0) * anchor_r for a in anchors]) ** 2

    for x1, y1, x2, y2 in np.asarray(lines).reshape(-1, 4):
        # ATTACHED TO A CALLOUT -- the identification, not the geometry.
        d1 = (x1 - ax) ** 2 + (y1 - ay) ** 2
        d2 = (x2 - ax) ** 2 + (y2 - ay) ** 2
        n1, n2 = (d1 < ar).any(), (d2 < ar).any()
        if not (n1 or n2):
            continue
        # WALK AWAY FROM THE CALLOUT, and stop where the leader stops.
        #
        # Extending the line across the whole frame was the last mistake:
        # past its target a leader's line keeps going, and any thin ink
        # that happens to be collinear gets erased. On the 657 that took
        # the dome outline, the casing hatching, the spring and the bottom
        # casing -- 33.9% of the ink. A leader ENDS where it points, so the
        # walk ends there too: follow it until the ink runs out.
        if n1:
            sx, sy, ex, ey = x1, y1, x2, y2
        else:
            sx, sy, ex, ey = x2, y2, x1, y1
        vx, vy = float(ex - sx), float(ey - sy)
        n = (vx * vx + vy * vy) ** 0.5
        if n < 2:
            continue
        vx, vy = vx / n, vy / n
        nx, ny = -vy, vx
        lead_deg = np.degrees(np.arctan2(vy, vx)) % 180.0
        followed += 1

        # BOUND THE WALK TO THE DETECTION. Extending 1.5x the frame let a
        # leader run on past its target along whatever was collinear -- the
        # dome's top outline and the stem on the 657. The Hough segment
        # already spans the leader; a small margin covers a tip clipped at
        # a crossing.
        L = n * overshoot
        t = np.arange(0.0, L, 0.5)
        px, py = sx + vx * t, sy + vy * t
        keep = (px >= 0) & (px < w) & (py >= 0) & (py < h)
        pts = np.stack([px[keep], py[keep]], axis=1)
        if len(pts) < 4:
            continue

        run, xs, ys, vals, mid = _cross_runs(graphics, pts, nx, ny, probe)
        on = vals[:, mid]
        thin = on & (run <= max_cross)

        gap = 0.0
        for i in range(len(pts)):
            if on[i]:
                gap = 0.0
                if thin[i]:
                    for d in range(-max_cross, max_cross + 1):
                        col = mid + d
                        if not vals[i, col]:
                            continue
                        yy, xx = ys[i, col], xs[i, col]
                        # PER LEADER, never pooled. Pooling this test over
                        # every detected line makes it vacuous: with a
                        # hundred leaders at varied angles, every
                        # orientation is within tolerance of something.
                        # Measured -- pooled, it changed nothing at all.
                        dd = abs(float(ang[yy, xx]) - lead_deg)
                        dd = min(dd, 180.0 - dd)
                        if dd <= align or coh[yy, xx] < coh_min:
                            remove[yy, xx] = True
            else:
                gap += 0.5
                if gap > stop_gap:
                    break

    out = ink.copy()
    out[remove] = 0
    return out, {"leaders": followed, "anchors": len(anchors),
                 "text": int(text.sum()), "removed": int(remove.sum()),
                 "removedFrac": round(float(remove.sum()) /
                                      max(int(ink.sum()), 1), 4)}


def main(argv):
    import native as N
    import segment as SG
    import score as scoring

    V = N.VAULT
    jobs = [
        ("657", os.path.join(V, "20 - Source Library", "Equipment Manuals",
                             "Actuators", "instruction-manual-fisher-657-dia"
                             "phragm-actuator-sizes-30-30i-through-70-70i-"
                             "87-en-11746662.pdf"), 24, (1820, 1050, 3300, 3300)),
        ("667", os.path.join(V, "20 - Source Library", "Equipment Manuals",
                             "Actuators", "d100310x012-667-diaphragm-actuator"
                             "-sizes-30-30i-76-76i-and-87-fisher.pdf"), 27, None),
    ]
    out_dir = os.path.join(HERE, "out", "leaders")
    os.makedirs(out_dir, exist_ok=True)

    print("\n  Callout-anchored leader removal, on the FULL page")
    print("  %-6s %8s %8s %9s %9s" %
          ("figure", "anchors", "leaders", "ink cut", "page px"))
    print("  " + "-" * 50)

    cleaned = {}
    for tag, pdf, page, bbox in jobs:
        meta, img = N.extract(pdf, page)
        ink = (img < 128).astype(np.uint8)
        out, rep = erase_leaders(ink)
        cleaned[tag] = (meta, ink, out, bbox)
        print("  %-6s %8d %8d %8.1f%% %9d"
              % (tag, rep["anchors"], rep["leaders"],
                 rep["removedFrac"] * 100, int(ink.sum())))
        v = cv2.cvtColor(np.full(ink.shape, 255, np.uint8), cv2.COLOR_GRAY2BGR)
        v[out > 0] = (50, 50, 50)
        v[(ink > 0) & (out == 0)] = (20, 30, 210)
        s = 1000.0 / max(ink.shape)
        cv2.imwrite(os.path.join(out_dir, tag + "-marked.png"),
                    cv2.resize(v, (int(ink.shape[1] * s),
                                   int(ink.shape[0] * s)),
                               interpolation=cv2.INTER_AREA))
        cv2.imwrite(os.path.join(out_dir, tag + "-clean.png"),
                    ((1 - out) * 255).astype(np.uint8))

    # score the 657 against the painting
    meta, ink, out, bbox = cleaned["657"]
    truth = scoring.load_truth()
    print("\n  657 scored against the painting")
    print("  %-26s %7s %8s %8s" % ("", "regions", "strictW", "mergedW"))
    print("  " + "-" * 54)
    for name, src in (("no erase", ink), ("callout-anchored erase", out)):
        crop = (N.crop_page_box(meta, (1 - src) * 255, bbox, 600) < 128
                ).astype(np.uint8)
        try:
            lab = SG.segment(crop, 1, 7)
            big = cv2.resize(lab.astype(np.int32), (1480, 2250),
                             interpolation=cv2.INTER_NEAREST)
            r = scoring.score(truth, big)
            print("  %-26s %7d %8.3f %8.3f"
                  % (name, r["regions"], r["strictWeighted"],
                     r["mergedWeighted"]))
        except SystemExit as e:
            print("  %-26s  %s" % (name, e))
    print("\n  wrote %s\n" % out_dir)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
