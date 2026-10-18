# -*- coding: utf-8 -*-
"""Segment the 657 Figure 6 with SAM, and score it against the painting.

    python lab/trials/sam_try.py [points_per_side]

WHY. Every hand-built segmentation in this lab tops out just above the
do-nothing floor: 0.236 strict against a 0.117 floor, and a measured
oracle ceiling of 0.339 for ANY merging of the enclosed-white regions.
That is not a tuning shortfall, it is the primitive being wrong -- a
painted part is a casting, and an enclosed white region is a chamber.

So this stops hand-building and asks a learned segmenter. Same scorer,
same painting, same frame, so the number is directly comparable to every
heuristic tried here.

The input is the leader-removed figure (lab/trials/leaders.py), because
leaders cut chambers into wedges and a segmenter should not have to learn
around draughting annotation.

CPU only on this machine, so a coarse point grid is the default. The
checkpoint is ViT-B, kept out of the repo.
"""
from __future__ import annotations

import os
import sys
import time

import cv2
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

SCRATCH = (r"C:\Users\E1552882\AppData\Local\Temp\claude"
           r"\C--Users-E1552882-Documents-Local-Projects-EmersonWorkbench"
           r"\98e38385-bdfc-4e66-b68c-44afcfbeb7b3\scratchpad")
CKPT = os.path.join(SCRATCH, "sam_vit_b.pth")
OUT = os.path.join(HERE, "out", "sam")


def main(argv):
    import torch
    from segment_anything import sam_model_registry, SamAutomaticMaskGenerator
    import native as N
    import leaders as L
    import score as scoring

    pps = int(argv[1]) if len(argv) > 1 else 16
    os.makedirs(OUT, exist_ok=True)

    V = N.VAULT
    pdf = os.path.join(V, "20 - Source Library", "Equipment Manuals",
                       "Actuators", "instruction-manual-fisher-657-diaphra"
                       "gm-actuator-sizes-30-30i-through-70-70i-87-en-"
                       "11746662.pdf")
    meta, img = N.extract(pdf, 24)
    ink = (img < 128).astype(np.uint8)
    clean, rep = L.erase_leaders(ink)
    print("  leaders removed: %d, %.1f%% of ink"
          % (rep["leaders"], rep["removedFrac"] * 100))

    crop = N.crop_page_box(meta, ((1 - clean) * 255).astype(np.uint8),
                           (1820, 1050, 3300, 3300), 600)
    rgb = cv2.cvtColor(crop, cv2.COLOR_GRAY2RGB)
    print("  input to SAM: %dx%d, points_per_side=%d"
          % (rgb.shape[1], rgb.shape[0], pps))

    torch.set_num_threads(max(1, (os.cpu_count() or 4)))
    sam = sam_model_registry["vit_b"](checkpoint=CKPT)
    sam.to("cpu")
    gen = SamAutomaticMaskGenerator(
        sam, points_per_side=pps,
        pred_iou_thresh=float(os.environ.get("SAM_IOU", 0.72)),
        stability_score_thresh=float(os.environ.get("SAM_STAB", 0.80)),
        crop_n_layers=int(os.environ.get("SAM_CROPS", 0)),
        box_nms_thresh=0.6,
        min_mask_region_area=300)

    t0 = time.time()
    masks = gen.generate(rgb)
    print("  SAM produced %d masks in %.0f s" % (len(masks), time.time() - t0))
    if not masks:
        return 1

    # smallest last, so small parts are not buried by large ones
    masks.sort(key=lambda m: -m["area"])
    lab = np.zeros(rgb.shape[:2], np.int32)
    for i, m in enumerate(masks):
        lab[m["segmentation"]] = i + 1

    big = cv2.resize(lab, (1480, 2250), interpolation=cv2.INTER_NEAREST)
    np.save(os.path.join(OUT, "cand-sam.npy"), big)

    truth = scoring.load_truth()
    rep2 = scoring.score(truth, big)
    scoring.table(rep2, "SAM  vit_b, points_per_side=%d" % pps)
    scoring.overlay(truth, big, os.path.join(OUT, "sam-overlay.png"))

    rng = np.random.default_rng(5)
    col = np.zeros(lab.shape + (3,), np.uint8)
    col[:] = 255
    for i in range(1, lab.max() + 1):
        col[lab == i] = tuple(int(x) for x in rng.integers(60, 235, 3))
    view = cv2.addWeighted(cv2.cvtColor(crop, cv2.COLOR_GRAY2BGR), 0.4,
                           col, 0.6, 0)
    view[crop < 128] = (30, 30, 30)
    cv2.imwrite(os.path.join(OUT, "sam-regions.png"), view)
    print("  heuristic best was strict 0.236 / merged 0.336; floor 0.117\n")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
