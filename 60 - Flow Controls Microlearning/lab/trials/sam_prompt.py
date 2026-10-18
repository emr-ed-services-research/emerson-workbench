# -*- coding: utf-8 -*-
"""Prompt SAM with Franz's own fill points.

    python lab/trials/sam_prompt.py [--max N]

Every fill he made is a LABELLED POINT -- "this pixel belongs to the
yoke" -- which is exactly SAM's point-prompt interface. 1,033 of them are
in the session log. This feeds them in and scores the result against the
painting they came from.

WHY THIS IS NOT CIRCULAR. The points carry a part NAME and a location;
they carry no boundary. SAM has to produce the extent, which is the whole
difficulty -- it is what 1,033 flood fills were for. So the question is
real: given a click per region, does SAM return the region Franz would
have filled?

THREE WAYS OF ASKING, reported separately because they mean different
things:

  per-point, SAM's own choice   each point prompted alone, taking the
                                variant SAM scores highest. This is the
                                honest production number: nothing here
                                consults the painting.
  per-point, oracle choice      same, but keeping whichever of SAM's three
                                variants best matches the painting. Not
                                achievable in production -- it is the
                                ceiling the per-point approach could reach
                                with a perfect variant chooser.
  per-part, all points at once  every point for a part as one multi-point
                                prompt, plus other parts' points as
                                NEGATIVE prompts. One mask per part, and
                                the negatives are what should cut the yoke
                                away from the air it encloses.
"""
from __future__ import annotations

import json
import os
import sys
import time

import cv2
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
PROJECT = os.path.dirname(os.path.dirname(HERE))
SCRATCH = (r"C:\Users\E1552882\AppData\Local\Temp\claude"
           r"\C--Users-E1552882-Documents-Local-Projects-EmersonWorkbench"
           r"\98e38385-bdfc-4e66-b68c-44afcfbeb7b3\scratchpad")
CKPT = os.path.join(SCRATCH, "sam_vit_b.pth")
OUT = os.path.join(HERE, "out", "sam667")
# Ground truth lives with the model, not beside the lab. See sam667.GT.
_GT = os.path.join(os.path.dirname(PROJECT), "55 - Interactive Models",
                   "Fisher 667 Working Model", "ground-truth")
LOG = os.path.join(_GT, "paint-session.jsonl")
FIG = os.path.join(_GT, "s0_crop_cleaned.png")
MIN_PART = 400


def fills():
    """The fill points, grouped by part, in log order."""
    by = {}
    for line in open(LOG, encoding="utf-8"):
        line = line.strip()
        if not line:
            continue
        try:
            r = json.loads(line)
        except ValueError:
            continue
        if r.get("op") != "fill" or not r.get("at"):
            continue
        by.setdefault(r["part"], []).append(tuple(r["at"]))
    return by


def iou(a, b):
    u = int((a | b).sum())
    return int((a & b).sum()) / float(u or 1)


def main(argv):
    import torch
    from segment_anything import sam_model_registry, SamPredictor
    import sam667 as S

    cap = None
    if "--max" in argv:
        cap = int(argv[argv.index("--max") + 1])

    tru, names = S.truth()
    # The log records the painter's LABEL -- "73 · Yoke" -- while the
    # palette carries key and name separately. Match on both spellings.
    pal = S.palette()
    name_to_id = {}
    for i, (k, n, _c) in enumerate(pal, 1):
        name_to_id[n] = i
        name_to_id["%d · %s" % (k, n)] = i
    pts = fills()
    print("  %d parts have fill points, %d points total"
          % (len(pts), sum(len(v) for v in pts.values())))

    g = cv2.imread(FIG, cv2.IMREAD_GRAYSCALE)
    rgb = cv2.cvtColor(g, cv2.COLOR_GRAY2RGB)

    torch.set_num_threads(max(1, os.cpu_count() or 4))
    sam = sam_model_registry["vit_b"](checkpoint=CKPT)
    sam.to("cpu")
    pred = SamPredictor(sam)
    t0 = time.time()
    pred.set_image(rgb)
    print("  image embedded in %.0f s" % (time.time() - t0))

    parts = [(p, v) for p, v in pts.items()
             if name_to_id.get(p) and (tru == name_to_id[p]).sum() >= MIN_PART]
    parts.sort(key=lambda kv: -int((tru == name_to_id[kv[0]]).sum()))

    own = {}      # honest: SAM's own variant choice
    orc = {}      # oracle: best variant against the painting
    grp = {}      # per part, one multi-point prompt with negatives
    t0 = time.time()
    for pname, plist in parts:
        pid = name_to_id[pname]
        t = (tru == pid)
        use = plist if cap is None else plist[:cap]
        a = np.zeros(tru.shape, bool)
        b = np.zeros(tru.shape, bool)
        for (x, y) in use:
            m, sc, _ = pred.predict(
                point_coords=np.array([[x, y]]),
                point_labels=np.array([1]), multimask_output=True)
            a |= m[int(np.argmax(sc))]
            b |= m[int(np.argmax([iou(mi, t) for mi in m]))]
        own[pname] = a
        orc[pname] = b

        # one prompt for the whole part: its own points positive, a
        # sample of every other part's points negative.
        neg = []
        for q, ql in parts:
            if q != pname:
                neg.extend(ql[:3])
        neg = neg[:40]
        pc = np.array([[x, y] for (x, y) in use] + neg, float)
        pl = np.array([1] * len(use) + [0] * len(neg))
        m, sc, _ = pred.predict(point_coords=pc, point_labels=pl,
                                multimask_output=True)
        grp[pname] = m[int(np.argmax(sc))]
        print("    %-34s %4d pts   own %.3f  oracle %.3f  grouped %.3f"
              % (pname, len(use), iou(a, t), iou(b, t), iou(grp[pname], t)))

    print("  prompted in %.0f s\n" % (time.time() - t0))
    w = np.array([int((tru == name_to_id[p]).sum()) for p, _ in parts], float)
    for label, d in (("per-point, SAM's own choice", own),
                     ("per-point, ORACLE variant", orc),
                     ("per-part, grouped + negatives", grp)):
        v = np.array([iou(d[p], (tru == name_to_id[p])) for p, _ in parts])
        print("  %-32s weighted IoU %.3f   mean %.3f"
              % (label, float((v * w).sum() / w.sum()), float(v.mean())))

    np.save(os.path.join(OUT, "prompted-own.npy"),
            np.stack([own[p] for p, _ in parts]))
    with open(os.path.join(OUT, "prompted-parts.json"), "w",
              encoding="utf-8", newline="\n") as fh:
        json.dump([p for p, _ in parts], fh, indent=1)
    print("\n  SAM automatic + naming was 0.454 at 41 clicks")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
