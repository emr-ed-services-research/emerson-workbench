# -*- coding: utf-8 -*-
"""Score a candidate segmentation against the painting.

    python lab/trials/score.py <candidate>            # score it
    python lab/trials/score.py --self                 # scorer sanity check
    python lab/trials/score.py --trivial              # the do-nothing baseline

WHY THIS EXISTS. The leader-removal work was judged by looking at renders,
and a version of it that REMOVED THE YOKE WALLS AND KEPT THE LEADERS was
called working, because the headline ink-removed figure barely moved
between the document where it worked and the one where it inverted.
Looking is how that got through. So no segmentation parameter is adopted
again until it has a number from this file.

THE TRUTH IS ALREADY IN THE REPO. `pipeline/parts2/*.png` in the 657
Working Model are the 15 part masks recovered from `s0_crop_painted.png`
by the pipeline's own `masks-from-paint.py`. They are read here, not
re-derived -- re-deriving would be a hand-made equivalent of a real
pipeline stage, and this repo has a rule about that. Nothing here writes
to them.

WHAT A CANDIDATE IS. An automatic method produces ANONYMOUS regions -- it
does not know which blob is the yoke. So a candidate is just a label image
in the s0_crop frame (1480x2250): 0 for background, 1..N for regions. Give
it as a .npy of ints, or as a directory of binary PNG masks. Naming the
parts is a separate problem and this file deliberately does not test it.

THE TWO SCORES, AND WHY BOTH

  strict    One candidate region per part, assigned optimally across the
            whole matrix at once (Hungarian). This is the honest score.
  merged    Every candidate region is given to the part it most overlaps,
            and the union is scored. This asks "is the BOUNDARY right,
            even if the part came out in pieces".

They differ in a way that decides what to do next. OVER-segmentation is
cheap -- the spring arriving as fifteen coil turns is fixed by merging
them. UNDER-segmentation is not -- once the upper and lower casings are
welded into one blob the boundary between them is gone and no later step
recovers it. So a candidate scoring strict 0.3 / merged 0.9 is close to
useful, one scoring strict 0.3 / merged 0.35 is not, and the single
number everyone would have quoted cannot tell them apart.

  splits    how many candidate regions landed in this part (over-seg)
  leak      the matched region's pixels belonging to OTHER parts, as a
            share of it (under-seg: the blob has swallowed a neighbour)
"""
from __future__ import annotations

import glob
import json
import os
import sys

import cv2
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
LAB = os.path.dirname(HERE)
PROJECT = os.path.dirname(LAB)
VAULT = os.path.dirname(PROJECT)
MODEL = os.path.join(VAULT, "55 - Interactive Models",
                     "Fisher 657 Working Model")
TRUTH_DIR = os.path.join(MODEL, "pipeline", "parts2")
CROP = os.path.join(MODEL, "ground-truth", "s0_crop.png")
MIN_REGION = 200   # px; below this a candidate region is speckle


# ----------------------------------------------------------------- truth

def load_truth():
    """The 15 painted parts, as recovered by the pipeline's own stage."""
    out = {}
    for f in sorted(glob.glob(os.path.join(TRUTH_DIR, "*.png"))):
        b = os.path.basename(f)[:-4]
        if b.startswith("_") or b.endswith("_inv"):
            continue
        m = cv2.imread(f, cv2.IMREAD_GRAYSCALE)
        if m is None:
            continue
        out[b] = m > 0
    if not out:
        raise SystemExit("no truth masks under " + TRUTH_DIR)
    return out


def truth_labels(truth):
    """Painted parts as one label image. Painted at descending area, so
    where two masks overlap the smaller part wins and a big part cannot
    eat a small one it happens to cover."""
    names = sorted(truth, key=lambda n: -int(truth[n].sum()))
    h, w = truth[names[0]].shape
    lab = np.zeros((h, w), np.int32)
    for i, n in enumerate(names):
        lab[truth[n]] = i + 1
    return lab, names


# ------------------------------------------------------------ assignment

def hungarian(cost):
    """Minimum-cost one-to-one assignment, rows -> columns. O(n^2 m).

    scipy is not installed here and a greedy stand-in would be 'about
    right', which is the failure mode this whole file exists to stop. This
    is the standard shortest-augmenting-path Hungarian, checked against a
    known matrix in --self. Returns [(row, col)]. Requires rows <= cols.
    """
    cost = np.asarray(cost, dtype=np.float64)
    n, m = cost.shape
    assert n <= m, "pad the matrix before calling"
    INF = float("inf")
    u = np.zeros(n + 1)
    v = np.zeros(m + 1)
    p = np.zeros(m + 1, dtype=int)      # p[j] = row matched to column j
    way = np.zeros(m + 1, dtype=int)

    for i in range(1, n + 1):
        p[0] = i
        j0 = 0
        minv = np.full(m + 1, INF)
        used = np.zeros(m + 1, dtype=bool)
        while True:
            used[j0] = True
            i0 = p[j0]
            delta = INF
            j1 = -1
            for j in range(1, m + 1):
                if used[j]:
                    continue
                cur = cost[i0 - 1, j - 1] - u[i0] - v[j]
                if cur < minv[j]:
                    minv[j] = cur
                    way[j] = j0
                if minv[j] < delta:
                    delta = minv[j]
                    j1 = j
            for j in range(m + 1):
                if used[j]:
                    u[p[j]] += delta
                    v[j] -= delta
                else:
                    minv[j] -= delta
            j0 = j1
            if p[j0] == 0:
                break
        while j0:
            j1 = way[j0]
            p[j0] = p[j1]
            j0 = j1
    return [(int(p[j]) - 1, j - 1) for j in range(1, m + 1) if p[j] > 0]


# --------------------------------------------------------------- scoring

def regions_for_part(cand, truth, names, want):
    """The candidate regions whose biggest overlap is `want`."""
    out = []
    for i in np.unique(cand):
        if i == 0:
            continue
        m = (cand == i)
        best, bestn = -1, None
        for q in names:
            o = int(np.count_nonzero(m & truth[q]))
            if o > best:
                best, bestn = o, q
        if best > 0 and bestn == want:
            out.append(m)
    return out


def score(truth, cand):
    """`cand` is an int label image in the painted frame."""
    tlab, names = truth_labels(truth)
    if cand.shape != tlab.shape:
        raise SystemExit("candidate is %dx%d, the painted frame is %dx%d"
                         % (cand.shape[1], cand.shape[0],
                            tlab.shape[1], tlab.shape[0]))

    ids = [int(i) for i in np.unique(cand)
           if i != 0 and int((cand == i).sum()) >= MIN_REGION]
    nt, nc = len(names), len(ids)
    if nc == 0:
        raise SystemExit("candidate has no regions above %d px" % MIN_REGION)

    tmask = [truth[n] for n in names]
    tarea = np.array([int(m.sum()) for m in tmask], np.int64)
    cmask = [(cand == i) for i in ids]
    carea = np.array([int(m.sum()) for m in cmask], np.int64)

    inter = np.zeros((nt, nc), np.int64)
    for a in range(nt):
        for b in range(nc):
            inter[a, b] = int(np.count_nonzero(tmask[a] & cmask[b]))
    union = tarea[:, None] + carea[None, :] - inter
    iou = np.where(union > 0, inter / np.maximum(union, 1), 0.0)

    # strict: one region per part, optimal over the whole matrix at once
    pad = max(nt, nc)
    big = np.zeros((pad, pad))
    big[:nt, :nc] = -iou
    strict = {}
    for r, c in hungarian(big):
        if r < nt and c < nc:
            strict[names[r]] = (float(iou[r, c]), c)

    # merged: every region to the part it most overlaps, then union
    owner = np.argmax(inter, axis=0)
    merged, splits = {}, {}
    for a, n in enumerate(names):
        mine = [b for b in range(nc) if owner[b] == a and inter[a, b] > 0]
        splits[n] = len(mine)
        if not mine:
            merged[n] = 0.0
            continue
        acc = np.zeros_like(tmask[a])
        for b in mine:
            acc |= cmask[b]
        i_ = int(np.count_nonzero(acc & tmask[a]))
        u_ = int(np.count_nonzero(acc | tmask[a]))
        merged[n] = i_ / float(u_ or 1)

    rows = []
    for a, n in enumerate(names):
        s_iou, b = strict.get(n, (0.0, None))
        leak = 0.0
        if b is not None:
            other = int(np.count_nonzero(cmask[b] & (tlab > 0) & ~tmask[a]))
            leak = other / float(carea[b] or 1)
        rows.append({"part": n, "truthPx": int(tarea[a]),
                     "strict": round(float(s_iou), 4),
                     "merged": round(float(merged[n]), 4),
                     "splits": int(splits[n]),
                     "leak": round(float(leak), 4)})

    w = tarea / float(tarea.sum())
    return {
        "regions": nc,
        "strictWeighted": round(float(sum(r["strict"] * wi
                                          for r, wi in zip(rows, w))), 4),
        "strictMean": round(float(np.mean([r["strict"] for r in rows])), 4),
        "mergedWeighted": round(float(sum(r["merged"] * wi
                                          for r, wi in zip(rows, w))), 4),
        "mergedMean": round(float(np.mean([r["merged"] for r in rows])), 4),
        "parts": rows,
    }


# ------------------------------------------------------------------ views

def overlay(truth, cand, path):
    """Where it is wrong: green agreed, red missed, orange over-reach."""
    base = cv2.imread(CROP, cv2.IMREAD_GRAYSCALE)
    if base is None:
        return
    img = cv2.cvtColor(base, cv2.COLOR_GRAY2BGR)
    tlab, names = truth_labels(truth)
    tint = img.copy()
    for n in names:
        t = truth[n]
        c = np.zeros_like(t)
        for m in regions_for_part(cand, truth, names, n):
            c |= m
        tint[t & c] = (90, 190, 90)
        tint[t & ~c] = (70, 70, 220)
        tint[~t & c] = (220, 150, 60)
    cv2.imwrite(path, cv2.addWeighted(img, 0.35, tint, 0.65, 0))


def table(rep, title):
    print("\n  %s" % title)
    print("  %-24s %9s %8s %8s %7s %6s" %
          ("part", "truth px", "strict", "merged", "splits", "leak"))
    print("  " + "-" * 70)
    for r in sorted(rep["parts"], key=lambda r: -r["truthPx"]):
        print("  %-24s %9d %8.3f %8.3f %7d %5.0f%%" %
              (r["part"], r["truthPx"], r["strict"], r["merged"],
               r["splits"], r["leak"] * 100))
    print("  " + "-" * 70)
    print("  %-24s %9s %8.3f %8.3f   area-weighted" %
          ("", "", rep["strictWeighted"], rep["mergedWeighted"]))
    print("  %-24s %9s %8.3f %8.3f   unweighted mean" %
          ("", "", rep["strictMean"], rep["mergedMean"]))
    print("  %d candidate regions above %d px\n" % (rep["regions"],
                                                    MIN_REGION))


# ------------------------------------------------------------------- load

def load_candidate(path):
    if os.path.isdir(path):
        lab = None
        for i, f in enumerate(sorted(glob.glob(os.path.join(path, "*.png")))):
            m = cv2.imread(f, cv2.IMREAD_GRAYSCALE)
            if m is None:
                continue
            if lab is None:
                lab = np.zeros(m.shape, np.int32)
            lab[m > 0] = i + 1
        if lab is None:
            raise SystemExit("no PNG masks in " + path)
        return lab
    if path.endswith(".npy"):
        return np.load(path).astype(np.int32)
    img = cv2.imread(path, cv2.IMREAD_GRAYSCALE)
    if img is None:
        raise SystemExit("could not read " + path)
    if len(np.unique(img)) <= 2:
        n, lab = cv2.connectedComponents((img > 0).astype(np.uint8), 8)
        return lab.astype(np.int32)
    return img.astype(np.int32)


def main(argv):
    args = argv[1:]
    truth = load_truth()

    if "--self" in args:
        # 1. the Hungarian, on a matrix whose optimum is known by hand
        c = np.array([[4.0, 1.0, 3.0],
                      [2.0, 0.0, 5.0],
                      [3.0, 2.0, 2.0]])
        got = sorted(hungarian(c))
        cost = sum(c[r, k] for r, k in got)
        print("\n  hungarian on a known 3x3: %s -> cost %.1f (optimum 5.0)"
              % (got, cost))
        if abs(cost - 5.0) > 1e-9:
            print("  THE ASSIGNMENT IS WRONG\n")
            return 1

        # 2. the scorer, against the painting itself: must be a clean 1.000
        tlab, _ = truth_labels(truth)
        rep = score(truth, tlab)
        table(rep, "SELF-CHECK   the painting scored against itself")
        bad = [r["part"] for r in rep["parts"] if r["strict"] < 0.999]
        if bad:
            print("  SCORER IS BROKEN -- not 1.000 for: %s\n"
                  % ", ".join(bad))
            return 1
        print("  verified: 1.000 on every part, assignment optimal.\n")
        return 0

    if "--trivial" in args:
        tlab, _ = truth_labels(truth)
        rep = score(truth, (tlab > 0).astype(np.int32))
        table(rep, "BASELINE   every part as ONE region "
                   "(what under-segmentation looks like)")
        return 0

    if not args:
        print("\n  usage: score.py <candidate.npy | dir-of-masks>")
        print("         score.py --self      check the scorer itself")
        print("         score.py --trivial   the one-blob baseline\n")
        return 1

    cand = load_candidate(args[0])
    rep = score(truth, cand)
    rep["candidate"] = args[0]
    table(rep, "CANDIDATE   " + os.path.basename(args[0]))
    out = os.path.join(HERE, "out")
    os.makedirs(out, exist_ok=True)
    with open(os.path.join(out, "score.json"), "w", encoding="utf-8",
              newline="\n") as fh:
        json.dump(rep, fh, indent=2)
    overlay(truth, cand, os.path.join(out, "score-overlay.png"))
    print("  wrote out/score.json and out/score-overlay.png\n")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
