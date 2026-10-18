# -*- coding: utf-8 -*-
"""Seek and destroy: identify a leader, follow it in, erase it precisely,
and stop only at a real crossing.

    python lab/trials/seek.py <body.png> [out.png]

Franz, 2026-10-17:
  "Once you've identified a leader line, seek and destroy. Follow it in and
   kill all except for intersections."
  "Most intersections are bad and you're not erasing the leader precisely
   enough so it shows no intersection."

THE BUG THAT SECOND NOTE NAMES. The intersection test was local ink in an
11x11 window. That is not an intersection test, it is a crowding test: a
leader running NEAR anything -- alongside a casing wall, across hatching,
through the spring -- reads as dense and is protected along its whole
length. Most of the protected pixels were not crossings at all, which is
why an entire fan of leaders survived on the left of the 667 while the
pass reported itself clean.

A CROSSING IS DIRECTIONAL. Another line crossing the leader puts ink
PERPENDICULAR to it. The leader's own stroke is one or two pixels across
no matter how long it runs. So at each step along the line, measure the
ink run crosswise: short means this is only the leader, and it goes; long
means something else is there, and those pixels stay.

That also makes the erase precise. It removes the leader's own pixels --
the perpendicular run it just measured -- instead of a fixed swathe, so
the lines it crosses are left clean and unbroken.
"""
from __future__ import annotations

import os
import sys

import cv2
import numpy as np

MAX_CROSS = 4     # px: a leader's own stroke, measured crosswise
PROBE = 9         # px: how far either side to look for a crossing
NEAR = 70         # px: how close to an edge a leader's entry must be
MIN_FRAC = 0.03   # a leader spans at least this much of the frame
HOUGH_THRESH = 14
MAX_GAP = 20


def _runs(ink, pts, nx, ny, probe=PROBE):
    """For each point, the length of the contiguous ink run crosswise."""
    h, w = ink.shape
    offs = np.arange(-probe, probe + 1)
    xs = np.rint(pts[:, 0][:, None] + nx * offs[None, :]).astype(np.int32)
    ys = np.rint(pts[:, 1][:, None] + ny * offs[None, :]).astype(np.int32)
    ok = (xs >= 0) & (xs < w) & (ys >= 0) & (ys < h)
    vals = np.zeros(xs.shape, bool)
    vals[ok] = ink[ys[ok], xs[ok]] > 0
    mid = probe
    # grow out from the centre while the ink is continuous
    run = np.zeros(len(pts), np.int32)
    alive_up = vals[:, mid].copy()
    run += alive_up
    for d in range(1, probe + 1):
        alive_up &= vals[:, mid + d]
        run += alive_up
    alive_dn = vals[:, mid].copy()
    for d in range(1, probe + 1):
        alive_dn &= vals[:, mid - d]
        run += alive_dn
    return run, xs, ys, vals, mid


def seek_and_destroy(ink, max_cross=MAX_CROSS, probe=PROBE, near=NEAR,
                     min_frac=MIN_FRAC, hough_thresh=HOUGH_THRESH,
                     max_gap=MAX_GAP):
    h, w = ink.shape
    lines = cv2.HoughLinesP(ink * 255, 1, np.pi / 720,
                            threshold=hough_thresh,
                            minLineLength=int(min_frac * max(h, w)),
                            maxLineGap=max_gap)
    remove = np.zeros_like(ink, dtype=bool)
    kept_at_crossing = 0
    followed = 0
    if lines is None:
        return ink.copy(), {"leaders": 0, "removed": 0, "removedFrac": 0.0,
                            "keptAtCrossings": 0}

    for x1, y1, x2, y2 in np.asarray(lines).reshape(-1, 4):
        on = lambda x, y: (x < near or y < near
                           or x > w - near or y > h - near)
        if not (on(x1, y1) or on(x2, y2)):
            continue
        vx, vy = float(x2 - x1), float(y2 - y1)
        n = (vx * vx + vy * vy) ** 0.5
        if n < 2:
            continue
        vx, vy = vx / n, vy / n
        nx, ny = -vy, vx                      # unit normal
        followed += 1

        # FOLLOW IT IN -- the full line across the frame, both directions.
        L = float(max(h, w)) * 1.5
        t = np.arange(-L, L, 0.5)
        px = x1 + vx * t
        py = y1 + vy * t
        keep = (px >= 0) & (px < w) & (py >= 0) & (py < h)
        pts = np.stack([px[keep], py[keep]], axis=1)
        if len(pts) < 4:
            continue

        run, xs, ys, vals, mid = _runs(ink, pts, nx, ny, probe)
        on_ink = vals[:, mid]
        thin = on_ink & (run <= max_cross)    # the leader alone
        kept_at_crossing += int((on_ink & ~thin).sum())

        # erase exactly the measured stroke, nothing wider
        for d in range(-probe, probe + 1):
            col = mid + d
            take = thin & vals[:, col] & (np.abs(d) <= max_cross)
            remove[ys[take, col], xs[take, col]] = True

    out = ink.copy()
    out[remove] = 0                            # and never add anything back
    return out, {"leaders": followed,
                 "removed": int(remove.sum()),
                 "removedFrac": round(float(remove.sum()) /
                                      max(int(ink.sum()), 1), 4),
                 "keptAtCrossings": kept_at_crossing}


def main(argv):
    if len(argv) < 2:
        print("\n  usage: seek.py <body.png> [out.png]\n")
        return 1
    src = argv[1]
    dst = argv[2] if len(argv) > 2 else os.path.splitext(src)[0] + "-seek.png"
    g = cv2.imread(src, cv2.IMREAD_GRAYSCALE)
    if g is None:
        print("could not read " + src)
        return 1
    ink = (g < 128).astype(np.uint8)
    out, rep = seek_and_destroy(ink)
    cv2.imwrite(dst, ((1 - out) * 255).astype(np.uint8))
    print("  %s" % os.path.basename(src))
    print("  %d leaders followed, %.1f%% of ink removed, %d px kept at crossings"
          % (rep["leaders"], rep["removedFrac"] * 100, rep["keptAtCrossings"]))
    print("  wrote %s" % dst)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
