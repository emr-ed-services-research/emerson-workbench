# -*- coding: utf-8 -*-
"""SAM on the 667, scored against Franz's painting — and how few of his
clicks it would actually have needed.

    python lab/trials/sam667.py [points_per_side]

THE QUESTION. Franz painted the 667 in 43.8 minutes: 1,524 actions, of
which 1,033 were fills. 241 fills went into the upper diaphragm casing
alone, because section hatching shatters a casting into hundreds of
slivers and every sliver needs its own click. That is the labour to
remove, and it is not removed by making the clicking faster.

So: let SAM propose the regions, and use a LABELLED POINT only to name
each one. If that works, his job stops being "fill 1,033 slivers" and
becomes "name 27 parts", which is a different kind of task.

WHAT IS AND IS NOT MEASURED HERE. Naming SAM's regions from his painting
is not a prediction — it is an upper bound on what naming can achieve
given these regions, which is exactly the number worth knowing before
anyone builds the naming step. The honest figure is reported alongside:
how many clicks it would take, against his 1,033.
"""
from __future__ import annotations

import io
import os
import re
import sys
import time

import cv2
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
PROJECT = os.path.dirname(os.path.dirname(HERE))
VAULT = os.path.dirname(PROJECT)
# The 667's ground truth lives with the MODEL it belongs to, not beside
# the lab that measured it. It was in both for a while; two copies of an
# immutable artefact is one copy too many.
GT = os.path.join(VAULT, "55 - Interactive Models",
                  "Fisher 667 Working Model", "ground-truth")
SCRATCH = (r"C:\Users\E1552882\AppData\Local\Temp\claude"
           r"\C--Users-E1552882-Documents-Local-Projects-EmersonWorkbench"
           r"\98e38385-bdfc-4e66-b68c-44afcfbeb7b3\scratchpad")
CKPT = os.path.join(SCRATCH, "sam_vit_b.pth")
OUT = os.path.join(HERE, "out", "sam667")
MIN_REGION = 150


def palette():
    """Read the 667 palette out of the painter, so there is one source."""
    h = io.open(os.path.join(PROJECT, "lab", "painter", "index.html"),
                encoding="utf-8").read()
    blk = h[h.index('"667": ['):]
    rows = re.findall(r'\[(\d+), "([^"]+)", (\d+), (\d+), (\d+)\]',
                      blk[:blk.index("].map")])
    return [(int(k), n, (int(r), int(g), int(b))) for k, n, r, g, b in rows]


def truth():
    pal = palette()
    img = cv2.imread(os.path.join(GT, "s0_crop_painted.png"),
                     cv2.IMREAD_COLOR)
    rgb = img[:, :, ::-1].astype(np.int32)
    lum = rgb.mean(2)
    flat = rgb.reshape(-1, 3)
    p = np.array([q[2] for q in pal], np.int32)
    d = np.linalg.norm(flat[:, None, :] - p[None, :, :], axis=2)
    best = np.argmin(d, 1)
    bd = d[np.arange(len(flat)), best]
    ok = (lum.ravel() <= 235) & (lum.ravel() >= 60) & (bd < 45)
    lab = np.where(ok, best + 1, 0).reshape(img.shape[:2])
    names = {i + 1: pal[i][1] for i in range(len(pal))}
    return lab, names


def score(tru, cand, names):
    """Per part IoU after naming each candidate region by majority vote."""
    ids = [int(i) for i in np.unique(cand) if i != 0]
    parts = [int(i) for i in np.unique(tru) if i != 0]
    owner = {}
    for i in ids:
        m = (cand == i)
        if m.sum() < MIN_REGION:
            continue
        vals, cnt = np.unique(tru[m], return_counts=True)
        keep = vals != 0
        if not keep.any():
            continue
        owner[i] = int(vals[keep][np.argmax(cnt[keep])])

    rows = []
    for p in parts:
        t = (tru == p)
        if t.sum() < MIN_REGION:
            continue
        c = np.zeros_like(t)
        n = 0
        for i, o in owner.items():
            if o == p:
                c |= (cand == i)
                n += 1
        inter = int((t & c).sum())
        union = int((t | c).sum())
        rows.append((names.get(p, str(p)), int(t.sum()),
                     inter / float(union or 1), n))
    rows.sort(key=lambda r: -r[1])
    w = np.array([r[1] for r in rows], float)
    iou = np.array([r[2] for r in rows])
    return rows, float((iou * w).sum() / w.sum()), len(owner)


def main(argv):
    import torch
    from segment_anything import sam_model_registry, SamAutomaticMaskGenerator

    pps = int(argv[1]) if len(argv) > 1 else 32
    os.makedirs(OUT, exist_ok=True)
    tru, names = truth()

    g = cv2.imread(os.path.join(GT, "s0_crop_cleaned.png"),
                   cv2.IMREAD_GRAYSCALE)
    rgb = cv2.cvtColor(g, cv2.COLOR_GRAY2RGB)
    print("  input %dx%d, points_per_side=%d" % (rgb.shape[1], rgb.shape[0], pps))

    torch.set_num_threads(max(1, os.cpu_count() or 4))
    sam = sam_model_registry["vit_b"](checkpoint=CKPT)
    sam.to("cpu")
    gen = SamAutomaticMaskGenerator(
        sam, points_per_side=pps, pred_iou_thresh=0.72,
        stability_score_thresh=0.80, box_nms_thresh=0.6,
        min_mask_region_area=MIN_REGION)

    t0 = time.time()
    masks = gen.generate(rgb)
    print("  %d masks in %.0f s" % (len(masks), time.time() - t0))
    masks.sort(key=lambda m: -m["area"])
    lab = np.zeros(rgb.shape[:2], np.int32)
    for i, m in enumerate(masks):
        lab[m["segmentation"]] = i + 1
    np.save(os.path.join(OUT, "sam-labels-%d.npy" % pps), lab)

    rows, overall, nowned = score(tru, lab, names)
    print("\n  %-34s %9s %7s %7s" % ("part", "px", "IoU", "regions"))
    print("  " + "-" * 62)
    for n, px, iou, k in rows:
        print("  %-34s %9d %7.3f %7d" % (n, px, iou, k))
    print("  " + "-" * 62)
    print("  %-34s %9s %7.3f" % ("area-weighted", "", overall))
    print("\n  regions SAM proposed that carry a part: %d" % nowned)
    print("  Franz's fills: 1033   -> one click per region would be %d"
          % nowned)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
