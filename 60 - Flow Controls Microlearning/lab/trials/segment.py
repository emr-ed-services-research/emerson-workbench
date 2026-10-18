# -*- coding: utf-8 -*-
"""Candidate segmentations of the 657 Figure 6, for score.py to judge.

    python lab/trials/segment.py           # run the grid, score every one
    python lab/trials/segment.py <id>      # one variant

Each variant produces a label image in the PAINTED FRAME -- the s0_crop
box (1820,1050)-(3300,3300) on the 600 DPI page render, 1480x2250 -- so it
can be scored directly against `pipeline/parts2/*.png`.

THE METHOD BEING TESTED. A painted part is a filled area bounded by
linework, so the candidate for a part is an enclosed white region:

    ink -> close the hatching -> label the non-ink -> drop the background
        -> grow each label back into the linework that bounds it

and the knobs are whether leaders are removed first, and how hard the
hatching is closed.

WHAT THIS IS REALLY FOR. Leader removal was assumed to be a prerequisite
and never tested as one. It can be tested here: run the same segmentation
with and without it and read the two scores. Note before starting that the
crop deliberately EXCLUDES the callout circle columns (preprocess.py says
so), so inside this frame a leader is already a clipped stub -- which is a
reason to doubt the assumption, not to trust it.
"""
from __future__ import annotations

import json
import os
import sys

import cv2
import numpy as np

import score as scoring
import native as nativestage

HERE = os.path.dirname(os.path.abspath(__file__))
VAULT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
MODEL = os.path.join(VAULT, "55 - Interactive Models",
                     "Fisher 657 Working Model")
PAGE = os.path.join(MODEL, "ground-truth", "p24-24.png")
BBOX = (1820, 1050, 3300, 3300)        # preprocess.py, verbatim
OUT = os.path.join(HERE, "out")
MIN_AREA = 1500                        # preprocess.py's own floor


NATIVE_PDF = os.path.join(VAULT, "20 - Source Library", "Equipment Manuals",
                          "Actuators", "instruction-manual-fisher-657-diaph"
                          "ragm-actuator-sizes-30-30i-through-70-70i-87-en-"
                          "11746662.pdf")
_native_cache = {}


def native_crop():
    """The figure at its own 300 ppi, cropped to the painted frame.

    This is what the pipeline's first stage SHOULD produce. `page_ink()`
    below is the current stage -- a 600 DPI render of the page, i.e. a 2x
    upsample of this. Both are kept so the two can be scored against each
    other rather than argued about.
    """
    if "c" not in _native_cache:
        meta, img = nativestage.extract(NATIVE_PDF, 24)
        crop = nativestage.crop_page_box(meta, img, BBOX, 600)
        _native_cache["c"] = ((crop < 128).astype(np.uint8), meta)
    return _native_cache["c"]


def page_ink():
    g = cv2.imread(PAGE, cv2.IMREAD_GRAYSCALE)
    if g is None:
        raise SystemExit("could not read " + PAGE)
    return (g < 128).astype(np.uint8)


def strokes(ink):
    d = cv2.distanceTransform(ink, cv2.DIST_L2, 5) * 2
    v = d[ink > 0]
    return d, float(np.percentile(v, 50)), float(np.percentile(v, 75))


def deleader(ink, anchored):
    """The straight-run remover, with thresholds taken from the image.

    Kept here because the question is whether it HELPS, which needs it
    runnable, not because it is trusted -- on its own it removes yoke
    walls. See PATH - segmentation without painting.md.
    """
    h, w = ink.shape
    dist, p50, p75 = strokes(ink)
    thin_max = 0.5 * (p50 + p75)
    cw = max(3, int(round(thin_max * 1.6)))
    heal = int(round(thin_max)) | 1

    anchors = []
    if anchored:
        bg = (1 - ink).astype(np.uint8)
        n, _, st, cen = cv2.connectedComponentsWithStats(bg, 8)
        for i in range(1, n):
            x, y, bw, bh, area = st[i]
            if x == 0 or y == 0 or x + bw >= w or y + bh >= h:
                continue
            if bw < 0.008 * w or bw > 0.05 * w:
                continue
            if not (0.6 < bw / float(bh) < 1.7):
                continue
            if area < 0.45 * bw * bh:
                continue
            anchors.append((cen[i][0], cen[i][1], max(bw, bh) * 0.5))

    lines = cv2.HoughLinesP(ink * 255, 1, np.pi / 720, threshold=100,
                            minLineLength=int(0.06 * max(h, w)), maxLineGap=8)
    arr = np.asarray(lines).reshape(-1, 4) if lines is not None \
        else np.zeros((0, 4), int)
    corridor = np.zeros_like(ink)
    for x1, y1, x2, y2 in arr:
        if anchored:
            near = any((x1 - cx) ** 2 + (y1 - cy) ** 2 < (r * 2.2) ** 2
                       or (x2 - cx) ** 2 + (y2 - cy) ** 2 < (r * 2.2) ** 2
                       for cx, cy, r in anchors)
            if not near:
                continue
        cv2.line(corridor, (int(x1), int(y1)), (int(x2), int(y2)), 1, cw)
    thin = (dist <= thin_max).astype(np.uint8)
    out = ink.copy()
    out[(corridor & ink & thin) > 0] = 0
    return cv2.morphologyEx(out, cv2.MORPH_CLOSE,
                            cv2.getStructuringElement(cv2.MORPH_ELLIPSE,
                                                      (heal, heal)))


def segment(ink_crop, close_r, grow):
    """Enclosed white regions, grown back into their own linework."""
    k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE,
                                  (close_r * 2 + 1, close_r * 2 + 1))
    closed = cv2.morphologyEx(ink_crop, cv2.MORPH_CLOSE, k)
    n, lab, st, _ = cv2.connectedComponentsWithStats(
        (1 - closed).astype(np.uint8), 4)

    h, w = ink_crop.shape
    out = np.zeros((h, w), np.int32)
    nxt = 0
    for i in range(1, n):
        x, y, bw, bh, area = st[i]
        if area < MIN_AREA:
            continue
        # THE EXTERIOR IS NOT A PART. The first run tested for a component
        # spanning the whole frame, which the outside-the-actuator region
        # does not do -- so it was kept, one 1.4-million-pixel candidate
        # region sitting over the entire background, and every score in
        # that run was computed with it in the set. Any component touching
        # the crop border is outside the drawing; the crop is deliberately
        # generous (preprocess.py) so no real part reaches the edge.
        if x == 0 or y == 0 or x + bw >= w or y + bh >= h:
            continue
        nxt += 1
        out[lab == i] = nxt

    for _ in range(grow):                             # claim the linework
        d = cv2.dilate(out.astype(np.float32),
                       np.ones((3, 3), np.uint8)).astype(np.int32)
        take = (out == 0) & (d > 0)
        out[take] = d[take]
    return out


def merge_weak(lab, ink, thresh, min_frontier=40):
    """Merge regions separated by HATCHING, keep those separated by a
    part boundary.

    This is where the scores pointed. The enclosed-white segmentation gets
    merged 0.339 against strict 0.152, with the yoke in 33 pieces and the
    spring in 14 -- so the boundaries are largely being FOUND and then
    fragmented, and fragmentation is the cheap failure to fix.

    What separates two fragments of one part is a hatch stroke; what
    separates two different parts is a contour. Those differ in THICKNESS,
    measured on this page as p25 2.0 px against p75 5.6 px -- and here
    thickness is a sound discriminator, unlike in the leader attempt where
    it had to fight geometry. So: grow every region until the plane is
    tiled, find the frontier between each adjacent pair, and merge the
    pair if the ink along it is thin.
    """
    h, w = lab.shape
    terr = lab.copy()
    # GROW ONLY THROUGH INK, AND ONLY A LITTLE. The first version tiled the
    # whole plane with 60 dilations. Regions then flowed across the
    # excluded exterior and met in open white, where the ink thickness is
    # zero -- so every pair read as "thin" and the whole drawing merged
    # into ONE region at every threshold. A frontier is only evidence about
    # a boundary if it lies on the boundary.
    for _ in range(12):
        d = cv2.dilate(terr.astype(np.float32),
                       np.ones((3, 3), np.uint8)).astype(np.int32)
        take = (terr == 0) & (d > 0) & (ink > 0)
        if not take.any():
            break
        terr[take] = d[take]

    dist = cv2.distanceTransform(ink, cv2.DIST_L2, 5) * 2
    pairs = {}
    for dy, dx in ((0, 1), (1, 0)):
        a = terr[:h - dy, :w - dx]
        b = terr[dy:, dx:]
        m = ((a != b) & (a > 0) & (b > 0)
             & (ink[:h - dy, :w - dx] > 0))   # the frontier must be on ink
        if not m.any():
            continue
        t = dist[:h - dy, :w - dx][m]
        for (x, y, th) in zip(a[m], b[m], t):
            k = (int(min(x, y)), int(max(x, y)))
            s = pairs.setdefault(k, [0, 0.0])
            s[0] += 1
            s[1] += float(th)

    parent = {}

    def find(x):
        while parent.get(x, x) != x:
            parent[x] = parent.get(parent[x], parent[x])
            x = parent[x]
        return x

    for (x, y), (n, tot) in pairs.items():
        if n < min_frontier:
            continue
        if tot / n < thresh:                  # thin frontier -> same part
            rx, ry = find(x), find(y)
            if rx != ry:
                parent[max(rx, ry)] = min(rx, ry)

    out = np.zeros_like(lab)
    remap, nxt = {}, 0
    for i in np.unique(lab):
        if i == 0:
            continue
        r = find(int(i))
        if r not in remap:
            nxt += 1
            remap[r] = nxt
        out[lab == i] = remap[r]
    return out


VARIANTS = [
    {"id": "close13-raw", "lead": None, "close": 13, "grow": 5},
    {"id": "close13-deleader", "lead": "plain", "close": 13, "grow": 5},
    {"id": "close13-anchored", "lead": "anchor", "close": 13, "grow": 5},
    {"id": "close7-raw", "lead": None, "close": 7, "grow": 5},
    {"id": "close21-raw", "lead": None, "close": 21, "grow": 5},
    {"id": "close31-raw", "lead": None, "close": 31, "grow": 5},
    {"id": "close13-raw-nogrow", "lead": None, "close": 13, "grow": 0},
    {"id": "native-c1-g5", "native": True, "lead": None, "close": 1, "grow": 5},
    {"id": "native-c1-g7", "native": True, "lead": None, "close": 1, "grow": 7},
    {"id": "native-c2-g5", "native": True, "lead": None, "close": 2, "grow": 5},
    {"id": "native-c0-g5", "native": True, "lead": None, "close": 0, "grow": 5},
    {"id": "close7-merge3.0", "lead": None, "close": 7, "grow": 5, "merge": 3.0},
    {"id": "close7-merge4.0", "lead": None, "close": 7, "grow": 5, "merge": 4.0},
    {"id": "close7-merge5.0", "lead": None, "close": 7, "grow": 5, "merge": 5.0},
    {"id": "close7-merge6.0", "lead": None, "close": 7, "grow": 5, "merge": 6.0},
    {"id": "close7-merge7.0", "lead": None, "close": 7, "grow": 5, "merge": 7.0},
]


def build(v):
    if v.get("native"):
        crop, _ = native_crop()
        lab = segment(crop, v["close"], v["grow"])
        if v.get("merge"):
            lab = merge_weak(lab, crop, v["merge"])
        # labels resampled to the painted frame; nearest keeps them labels
        return cv2.resize(lab.astype(np.int32), (1480, 2250),
                          interpolation=cv2.INTER_NEAREST)
    ink = page_ink()
    if v["lead"]:
        ink = deleader(ink, v["lead"] == "anchor")
    crop = ink[BBOX[1]:BBOX[3], BBOX[0]:BBOX[2]]
    lab = segment(crop, v["close"], v["grow"])
    if v.get("merge"):
        lab = merge_weak(lab, crop, v["merge"])
    return lab


def main(argv):
    os.makedirs(OUT, exist_ok=True)
    want = set(argv[1:])
    truth = scoring.load_truth()
    rows = []

    print("\n  657 Figure 6, scored against the painting")
    print("  %-22s %7s %8s %8s %8s %8s" %
          ("variant", "regions", "strictW", "mergedW", "strictM", "mergedM"))
    print("  " + "-" * 70)

    for v in VARIANTS:
        if want and v["id"] not in want:
            continue
        lab = build(v)
        np.save(os.path.join(OUT, "cand-" + v["id"] + ".npy"), lab)
        rep = scoring.score(truth, lab)
        rep["variant"] = v
        rows.append(rep)
        print("  %-22s %7d %8.3f %8.3f %8.3f %8.3f" %
              (v["id"], rep["regions"], rep["strictWeighted"],
               rep["mergedWeighted"], rep["strictMean"], rep["mergedMean"]))

    if rows:
        best = max(rows, key=lambda r: r["strictWeighted"])
        print("  " + "-" * 70)
        print("  best strict (area-weighted): %s at %.3f"
              % (best["variant"]["id"], best["strictWeighted"]))
        print("  the one-blob floor is 0.117; the painting itself is 1.000\n")
        scoring.table(best, "BEST   " + best["variant"]["id"])
        scoring.overlay(truth,
                        np.load(os.path.join(
                            OUT, "cand-" + best["variant"]["id"] + ".npy")),
                        os.path.join(OUT, "score-overlay.png"))
        with open(os.path.join(OUT, "segment-results.json"), "w",
                  encoding="utf-8", newline="\n") as fh:
            json.dump(rows, fh, indent=2)
        print("  wrote out/segment-results.json, out/score-overlay.png\n")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
