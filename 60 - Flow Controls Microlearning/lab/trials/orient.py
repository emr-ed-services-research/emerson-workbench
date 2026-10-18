# -*- coding: utf-8 -*-
"""Erase a leader only where the ink is actually going the leader's way.

Scored against Franz's own erase of the 667 -- 21 minutes, 797 actions --
which is ground truth, not an approximation of it.

THE FAULT THIS FIXES. The crossing test asks "is there ink perpendicular
to the leader?". That is right for a crossing and wrong for anything that
merely runs ALONGSIDE. Section hatching is a field of thin parallel lines,
so where a leader lies along the hatch angle the test sees a lone thin
stroke and erases the hatching. Measured against Franz's version the
damage sat exactly there: precision 0.642, concentrated on casing
hatching, the spring outline and the stem threads.

So ask what direction the ink itself has. A structure tensor gives the
dominant local orientation; a pixel is erased only when that agrees with
THE LEADER BEING FOLLOWED. Per leader, not pooled -- pooling the test over
every detected line makes it vacuous, because with a hundred leaders at
varied angles every orientation is within tolerance of something. That was
measured too: pooled, it changed nothing at all.
"""
from __future__ import annotations

import os
import sys

import cv2
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import seek as S  # noqa: E402

ALIGN_DEG = 25.0     # how far local orientation may differ from the leader
COH_MIN = 0.45       # below this the local field has no clear direction


def orientation(ink, win=11):
    g = ink.astype(np.float32)
    gx = cv2.Sobel(g, cv2.CV_32F, 1, 0, ksize=5)
    gy = cv2.Sobel(g, cv2.CV_32F, 0, 1, ksize=5)
    k = (win | 1, win | 1)
    jxx = cv2.GaussianBlur(gx * gx, k, 0)
    jxy = cv2.GaussianBlur(gx * gy, k, 0)
    jyy = cv2.GaussianBlur(gy * gy, k, 0)
    theta = 0.5 * np.arctan2(2 * jxy, jxx - jyy)
    coh = np.sqrt((jxx - jyy) ** 2 + 4 * jxy ** 2) / (jxx + jyy + 1e-9)
    return (np.degrees(theta) + 90.0) % 180.0, coh


def erase(ink, max_cross=S.MAX_CROSS, probe=S.PROBE, near=S.NEAR,
          min_frac=S.MIN_FRAC, hough_thresh=S.HOUGH_THRESH,
          max_gap=S.MAX_GAP, align=ALIGN_DEG, coh_min=COH_MIN):
    h, w = ink.shape
    ang, coh = orientation(ink)
    lines = cv2.HoughLinesP(ink * 255, 1, np.pi / 720, threshold=hough_thresh,
                            minLineLength=int(min_frac * max(h, w)),
                            maxLineGap=max_gap)
    remove = np.zeros_like(ink, dtype=bool)
    n_lead = 0
    if lines is None:
        return ink.copy(), {"leaders": 0, "removedFrac": 0.0}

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
        nx, ny = -vy, vx
        d = np.degrees(np.arctan2(vy, vx)) % 180.0
        n_lead += 1

        L = float(max(h, w)) * 1.5
        t = np.arange(-L, L, 0.5)
        px, py = x1 + vx * t, y1 + vy * t
        keep = (px >= 0) & (px < w) & (py >= 0) & (py < h)
        pts = np.stack([px[keep], py[keep]], axis=1)
        if len(pts) < 4:
            continue

        run, xs, ys, vals, mid = S._runs(ink, pts, nx, ny, probe)
        thin = vals[:, mid] & (run <= max_cross)
        for dd in range(-max_cross, max_cross + 1):
            col = mid + dd
            take = thin & vals[:, col]
            if not take.any():
                continue
            yy, xx = ys[take, col], xs[take, col]
            a = ang[yy, xx]
            diff = np.abs(a - d)
            diff = np.minimum(diff, 180.0 - diff)
            ok = (diff <= align) | (coh[yy, xx] < coh_min)
            remove[yy[ok], xx[ok]] = True

    out = ink.copy()
    out[remove] = 0
    return out, {"leaders": n_lead,
                 "removedFrac": round(float(remove.sum()) /
                                      max(int(ink.sum()), 1), 4)}
