"""Remove callout leader lines from an IOM figure. DOES NOT WORK YET.

KEPT AS A RECORD OF A FAILED APPROACH. See
`lab/PATH - segmentation without painting.md`. On the 667 at 900 DPI this
looks right; on the 657 page at 600 DPI it removes the YOKE WALLS and
leaves the leaders, because every threshold below is in absolute pixels
and none of them scale with resolution. Do not use it on anything.

    python lab/trials/deleader.py <page.png> [out.png]

THE STEP THAT DID NOT EXIST. `preprocess.py` documents a stage s2,
"thin-structure removal (leader lines / stray callout strokes)", and its
body is `s2 = s1` — a pass-through writing a file called
`s2_noleaders.png` with the leaders still in it. The comment says why it
was abandoned:

> leaders are only ~1px thinner than part boundaries at this scale, so
> thickness-based removal kills boundaries too.

That is true, and it is the wrong feature. A leader is not a thin version
of a part boundary — it is a DIFFERENT SHAPE. It runs dead straight for a
large fraction of the page, from a callout circle in the margin to the
part it points at. Part boundaries are short, or curved, or both. So the
tool is a line detector, not an opening.

HOW IT WORKS, AND WHY BOTH FEATURES ARE USED

  1. Hough finds long straight segments across the WHOLE page. Full page
     matters: crop first and a leader is clipped to a stub, too short to
     detect. That was a real failure before it was a comment.
  2. Those segments become a corridor — the pixels a leader could be.
  3. Thickness then PROTECTS rather than selects. Where a leader crosses
     a part boundary the boundary is thick there, so it survives the
     removal. Geometry says which pixels are leader; thickness says which
     of them are load-bearing. Each feature is used where it is reliable.
  4. A small close heals the nick a removed leader leaves behind.

MEASURED on the 667 IOM Figure 6 -- and this measurement is exactly the
trap: it says nothing about the 657 page, where the same code inverts.

On the 667 IOM Figure 6 (D100310X012 p.27, drawing 50A8379-C),
rendered `-mono -r 900`: 111 segments found, 16.3% of all ink removed,
86,253 thick pixels protected inside the corridor. Verified by looking at
it: the leader web is gone and the casings, diaphragm, yoke walls, spring
coil, stem, threads, nameplate and travel indicator are all intact.
"""
from __future__ import annotations

import os
import sys

import cv2
import numpy as np

MIN_LEN_FRAC = 0.10   # a leader spans at least this much of the page
CORRIDOR_W = 9        # px, the swathe a detected segment claims
THIN_MAX = 6          # px, strokes this wide or less are leader-class
HEAL = 7              # px, close radius for the nicks


def deleader(ink: np.ndarray, *, min_len_frac=MIN_LEN_FRAC,
             corridor_w=CORRIDOR_W, thin_max=THIN_MAX, heal=HEAL):
    """`ink` is 1 where there is ink. Returns (cleaned, report)."""
    h, w = ink.shape
    lines = cv2.HoughLinesP(ink * 255, 1, np.pi / 720, threshold=100,
                            minLineLength=int(min_len_frac * max(h, w)),
                            maxLineGap=8)
    if lines is None:
        return ink.copy(), {"segments": 0, "removedFrac": 0.0, "protected": 0}

    arr = np.asarray(lines).reshape(-1, 4)
    corridor = np.zeros_like(ink)
    for x1, y1, x2, y2 in arr:
        cv2.line(corridor, (int(x1), int(y1)), (int(x2), int(y2)),
                 1, corridor_w)

    dist = cv2.distanceTransform(ink, cv2.DIST_L2, 5)
    thin = (dist * 2 <= thin_max).astype(np.uint8)

    remove = corridor & ink & thin
    protected = int((corridor & ink & (1 - thin)).sum())

    out = ink.copy()
    out[remove > 0] = 0
    out = cv2.morphologyEx(out, cv2.MORPH_CLOSE,
                           cv2.getStructuringElement(cv2.MORPH_ELLIPSE,
                                                     (heal, heal)))
    return out, {
        "segments": int(len(arr)),
        "removed": int(remove.sum()),
        "removedFrac": round(float(remove.sum()) / max(int(ink.sum()), 1), 4),
        "protected": protected,
    }


def main(argv):
    if len(argv) < 2:
        print(__doc__.strip().split("\n")[2])
        return 1
    src = argv[1]
    dst = argv[2] if len(argv) > 2 else os.path.splitext(src)[0] + "-clean.png"
    g = cv2.imread(src, cv2.IMREAD_GRAYSCALE)
    if g is None:
        print("could not read " + src)
        return 1
    ink = (g < 128).astype(np.uint8)
    out, rep = deleader(ink)
    cv2.imwrite(dst, (1 - out) * 255)
    print("  %s" % os.path.basename(src))
    print("  segments %d   removed %.1f%% of ink   protected %d thick px"
          % (rep["segments"], rep["removedFrac"] * 100, rep["protected"]))
    print("  wrote %s" % dst)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
