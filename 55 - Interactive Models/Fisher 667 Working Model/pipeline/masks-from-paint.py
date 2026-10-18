# -*- coding: utf-8 -*-
"""Build the 667 part masks from Franz's painted ground truth.

    python pipeline/masks-from-paint.py

Stage 5 of the chain, the 667's equivalent of the 657's script of the
same name. Two deliberate differences, both improvements the 657 could
not have had:

ONE -- THE PALETTE IS DECLARED, NOT DISCOVERED. The 657 was painted in
whatever editor was to hand, so its script quantises the histogram and
discovers which colours were used. The 667 was painted in the Figure
Painter, which writes the palette it was given: thirty entries, named and
numbered from the 667 IOM's own key (D100310X012 pp. 25-26), separated by
at least 65 in RGB. So the colours are known exactly and the assignment
is a lookup, not an inference. A pixel that matches nothing within CAP is
left unassigned rather than guessed at.

TWO -- THE FIGURE IS AT ITS NATIVE RESOLUTION. The 657 chain renders the
PDF page at 600 DPI. The figure in these IOMs is an embedded CCITT G4
stencil at 300 ppi, so that render is a 2x upsample. The 667 is extracted
at native (lab/trials/native.py, registration match 0.9104, the stencil
stored rotated 180 degrees) and cropped to the body at (295,50)-(1310,1875).

THE MASTER COORDINATE FRAME for this model is that crop: 1015 x 1825.
Every mask and every model coordinate downstream lives in it. Never
re-crop, for the same reason the 657's README gives.

The leaders were erased by hand before painting (ground-truth/
erase-session.jsonl: 797 actions, 21.3 minutes) and the parts filled on
the cleaned figure (paint-session.jsonl: 1,524 actions, 43.8 minutes).
Both logs are kept because they are ground truth in their own right.
"""
from __future__ import annotations

import io
import json
import os
import re
import sys

import cv2
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
MODEL = os.path.dirname(HERE)
VAULT = os.path.dirname(os.path.dirname(MODEL))
PAINTED = os.path.join(MODEL, "ground-truth", "s0_crop_painted.png")
CLEANED = os.path.join(MODEL, "ground-truth", "s0_crop_cleaned.png")
OUT = os.path.join(HERE, "parts")
PAINTER = os.path.join(VAULT, "60 - Flow Controls Microlearning",
                       "lab", "painter", "index.html")

CAP = 45          # max RGB distance to a palette entry, as the 657 uses
GROW = 5          # px of linework each part may claim, as the 657 uses
MIN_PART = 150    # px below which a colour is a stray click, not a part
MIN_PIECE = 25    # px below which a PIECE of a part is a misclick


def palette():
    """The declared 667 palette, read from the Painter so there is one
    source for it. Returns [(key, name, (r,g,b))]."""
    h = io.open(PAINTER, encoding="utf-8").read()
    blk = h[h.index('"667": ['):]
    rows = re.findall(r'\[(\d+), "([^"]+)", (\d+), (\d+), (\d+)\]',
                      blk[:blk.index("].map")])
    if not rows:
        raise SystemExit("could not read the 667 palette from the Painter")
    return [(int(k), n, (int(r), int(g), int(b))) for k, n, r, g, b in rows]


def slug(key, name):
    s = name.lower().replace(",", "").replace("/", "-")
    s = re.sub(r"[^a-z0-9]+", "-", s).strip("-")
    return "%03d-%s" % (key, s)


def main():
    pal = palette()
    img = cv2.imread(PAINTED, cv2.IMREAD_COLOR)
    if img is None:
        raise SystemExit("no painted ground truth at " + PAINTED)
    h, w = img.shape[:2]
    print("  painted frame %dx%d, palette of %d" % (w, h, len(pal)))

    rgb = img[:, :, ::-1].astype(np.int32)
    lum = rgb.mean(axis=2)
    flat = rgb.reshape(-1, 3)
    p = np.array([q[2] for q in pal], np.int32)
    d = np.linalg.norm(flat[:, None, :] - p[None, :, :], axis=2)
    best = np.argmin(d, axis=1)
    bestd = d[np.arange(len(flat)), best]

    white = lum.ravel() > 235
    black = lum.ravel() < 60
    assigned = np.where((~white) & (~black) & (bestd < CAP),
                        best + 1, 0).reshape(h, w).astype(np.int32)

    # Grow each part into the linework that bounds it, exactly as the 657
    # does: a boundary belongs to the part it encloses, and a flood fill
    # stops short of it.
    ink = (~white).reshape(h, w) & (assigned == 0)
    for _ in range(GROW):
        dil = cv2.dilate(assigned.astype(np.float32),
                         np.ones((3, 3), np.uint8)).astype(np.int32)
        take = ink & (assigned == 0) & (dil > 0)
        assigned[take] = dil[take]
        ink = ink & (assigned == 0)

    os.makedirs(OUT, exist_ok=True)
    k3 = np.ones((3, 3), np.uint8)
    index = []
    print("\n  %-34s %9s %7s %7s" % ("part", "px", "parts", "bbox"))
    print("  " + "-" * 64)
    for i, (key, name, col) in enumerate(pal):
        m = ((assigned == i + 1).astype(np.uint8)) * 255
        if int((m > 0).sum()) < MIN_PART:
            continue
        m = cv2.morphologyEx(m, cv2.MORPH_OPEN, k3)
        m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, k3)

        # DROP MISCLICKS, AND ONLY MISCLICKS. Two specks of stem-connector
        # colour, 15 px and 9 px, sat at the very top of the figure where
        # that part cannot be. The floor is absolute and tiny on purpose:
        # several parts are legitimately in many pieces -- the spring is
        # fourteen coils, the cap screws nine heads -- so a relative
        # threshold would eat real geometry.
        n, lab, st, _ = cv2.connectedComponentsWithStats(
            (m > 0).astype(np.uint8), 8)
        dropped = 0
        for j in range(1, n):
            if st[j, cv2.CC_STAT_AREA] < MIN_PIECE:
                m[lab == j] = 0
                dropped += int(st[j, cv2.CC_STAT_AREA])
        if dropped:
            print("      (dropped %d px of specks from %s)" % (dropped, name))
        n, _, st, _ = cv2.connectedComponentsWithStats(
            (m > 0).astype(np.uint8), 8)
        ys, xs = np.where(m > 0)
        if not len(xs):
            continue
        bb = [int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())]
        f = slug(key, name)
        cv2.imwrite(os.path.join(OUT, f + ".png"), m)
        index.append({"key": key, "name": name, "file": f + ".png",
                      "rgb": list(col), "px": int((m > 0).sum()),
                      "pieces": n - 1, "bbox": bb})
        print("  %-34s %9d %7d  %s" % ("%d · %s" % (key, name),
                                       int((m > 0).sum()), n - 1, bb))

    # the model's vertical centreline, measured rather than assumed
    big = [r for r in index if r["px"] > 20000]
    cx = float(np.mean([(r["bbox"][0] + r["bbox"][2]) / 2.0 for r in big]))
    cover = sum(r["px"] for r in index)
    meta = {
        "frame": [w, h],
        "source": {
            "pdf": "20 - Source Library/Equipment Manuals/Actuators/"
                   "d100310x012-667-diaphragm-actuator-sizes-30-30i-76-76i-"
                   "and-87-fisher.pdf",
            "page": 27, "figure": "Figure 6, drawing 50A8379-C",
            "nativePpi": 300, "bodyCrop": [295, 50, 1310, 1875],
        },
        "centrelineX": round(cx, 1),
        "parts": index,
    }
    with open(os.path.join(HERE, "parts-index.json"), "w",
              encoding="utf-8", newline="\n") as fh:
        json.dump(meta, fh, indent=2)
    print("  " + "-" * 64)
    print("  %d parts, %d px painted (%.1f%% of frame)"
          % (len(index), cover, 100.0 * cover / (w * h)))
    print("  measured centreline x = %.1f" % cx)
    print("  wrote pipeline/parts/ and pipeline/parts-index.json")
    return 0


if __name__ == "__main__":
    sys.exit(main())
