# -*- coding: utf-8 -*-
"""Erase callout leaders the way Franz does it by hand.

    python lab/trials/erase.py <body.png> [out.png]

HIS PROCEDURE, IN HIS WORDS (2026-10-17):

    "I make the erase tool as large as I can and I delete all the callout
     bubbles and as much of the leader lines that I can quickly. Then I
     erase the leader lines up to the outer edge of the diagram. I never
     delete the line where it intersects other lines. I delete outside the
     intersections. That way, I'm never adding back lines, I'm only
     erasing leader lines that are surrounded by white space."

Three rules, and every one of them fixes a specific thing that went wrong
in the automated attempts:

  1. ONLY ERASE INK SURROUNDED BY WHITE. Local, not global. Every earlier
     attempt tried to decide "is this line a leader or a wall", which is
     the hard question. This never asks it. Ink with white on both sides
     can be deleted because deleting it cannot break anything.

  2. NEVER CUT AN INTERSECTION. The attempts cut straight through
     junctions, which is exactly how the yoke walls got broken: a leader
     crossing a wall took the wall with it.

  3. NEVER ADD INK BACK. The attempts finished with a morphological close
     to "heal" the nicks. That invents boundaries. A correct erase leaves
     nothing to heal.

  4. STOP AT THE OUTER EDGE OF THE DIAGRAM. Without this the erase runs
     from the border along an isolated path onto a part contour and takes
     the whole contour -- measured: it ate the 667's entire yoke wall.

WHAT IS AND IS NOT CLAIMED. This reproduces the hand procedure and is
non-destructive by construction. Whether it IMPROVES SEGMENTATION is a
separate question, answered only by `score.py` against the painting --
three earlier leader removers all looked plausible and scored worse.
"""
from __future__ import annotations

import os
import sys

import cv2
import numpy as np

ISO_R = 5        # window radius for "is this ink surrounded by white"
ISO_MAX = 28     # ink allowed in that window; a lone 1 px line gives 11-15
GRACE = 6        # px inside the silhouette the erase may still reach


SAFE_ISO = 20     # strict enough that a junction always breaks isolation


def _reach(ink, iso, iso_r=ISO_R):
    """Isolated ink connected to the crop border. No silhouette involved."""
    k = 2 * iso_r + 1
    local = cv2.boxFilter(ink.astype(np.float32), -1, (k, k), normalize=False)
    thin = ((ink > 0) & (local <= iso)).astype(np.uint8)
    n, lab = cv2.connectedComponents(thin, 8)
    edge = np.concatenate([lab[0, :], lab[-1, :], lab[:, 0], lab[:, -1]])
    return np.isin(lab, [int(x) for x in np.unique(edge) if x != 0]) & (ink > 0)


def silhouette(ink, close_r=31):
    """The outer edge of the diagram, derived in two stages.

    WHY TWO STAGES. Defining the footprint from enclosed white, or from
    dense ink, or from either union, all stop at the INNER contour of a
    casing wall. The wall is drawn as two lines with a white band between
    them, and that band is open where the casing meets the yoke, so it is
    neither enclosed nor dense. The outer contour -- the actuator's actual
    perimeter -- then falls outside the silhouette and gets erased. That
    happened: the whole lower casing of the 667, both verticals and the
    curved bottom. Dilating does not fix it (15.0% -> 12.3% of ink outside
    at a dilation of 51, with the perimeter still out).

    Worse, the interior-loss metric read 0.00% through all of it, because
    it measures against this same silhouette and cannot see its own error.
    It took a person looking at the picture to catch it.

    So: first a STRICT erase that is known to preserve the perimeter
    (SAFE_ISO -- at iso 20 the perimeter survives, at 40 and 75 it does
    not). What remains is the body with its leaders mostly gone, and its
    largest connected component is the drawing. Fill that component's
    outer contour and the perimeter is inside the silhouette by
    construction, because it IS the contour. Ink outside falls from 15.0%
    to 5.1%, and what is left outside is leaders.
    """
    safe = ink.copy()
    safe[_reach(ink, SAFE_ISO)] = 0
    n, lab, st, _ = cv2.connectedComponentsWithStats(safe, 8)
    if n < 2:
        return np.ones_like(ink)
    i = 1 + int(np.argmax(st[1:, cv2.CC_STAT_AREA]))
    body = (lab == i).astype(np.uint8)
    cnts, _ = cv2.findContours(body, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    sil = np.zeros_like(ink)
    if cnts:
        cv2.drawContours(sil, cnts, -1, 1, -1)
    return cv2.morphologyEx(sil, cv2.MORPH_CLOSE,
                            cv2.getStructuringElement(cv2.MORPH_ELLIPSE,
                                                      (close_r, close_r)))


def erase(ink, iso_r=ISO_R, iso_max=ISO_MAX, grace=GRACE,
          inside_pass=True, iso_inside=None):
    h, w = ink.shape
    k = 2 * iso_r + 1
    local = cv2.boxFilter(ink.astype(np.float32), -1, (k, k), normalize=False)
    thin = ((ink > 0) & (local <= iso_max)).astype(np.uint8)   # rule 1

    n, lab = cv2.connectedComponents(thin, 8)                  # rule 2:
    border = np.concatenate([lab[0, :], lab[-1, :],            # junctions
                             lab[:, 0], lab[:, -1]])           # are not in
    ids = [int(x) for x in np.unique(border) if x != 0]        # `thin`, so
    reach = np.isin(lab, ids)                                  # growth stops

    # rule 4. NOT eroded: the silhouette's own edge IS the diagram's outer
    # contour, and eroding it hands that contour to the eraser -- which it
    # took, 8.4% of the ink inside the diagram.
    sil = silhouette(ink)
    keep_in = sil > 0

    remove = reach & (ink > 0) & ~keep_in

    # A PERIMETER ENCLOSES SOMETHING. A LEADER ENCLOSES NOTHING.
    #
    # The silhouette alone is not enough. A casing wall is drawn as two
    # contours; the silhouette reached the inner one and the dilation
    # never reached the outer one, so the actuator's true perimeter fell
    # "outside the diagram" and was erased -- the whole lower casing of
    # the 667, both verticals and the curved bottom. The interior-loss
    # metric read 0.00% throughout, because it measures against this same
    # silhouette and so cannot see its own error.
    #
    # The real discriminator is the one a person uses: an outline BOUNDS a
    # region, a leader bounds nothing. So any candidate that runs alongside
    # white the drawing encloses is structure, and is kept.
    nbg, bl = cv2.connectedComponents((1 - ink).astype(np.uint8), 8)
    ed = np.concatenate([bl[0, :], bl[-1, :], bl[:, 0], bl[:, -1]])
    enclosed = ~np.isin(bl, [int(x) for x in np.unique(ed) if x != 0])         & (ink == 0)
    near_enclosed = cv2.dilate(enclosed.astype(np.uint8),
                               np.ones((5, 5), np.uint8)) > 0
    nc, clab = cv2.connectedComponents(remove.astype(np.uint8), 8)
    bounding = 0
    for i in range(1, nc):
        comp = (clab == i)
        if (comp & near_enclosed).sum() > 0.08 * comp.sum():
            remove[comp] = False       # it bounds a region: structure
            bounding += 1
    out = ink.copy()
    out[remove] = 0                                            # rule 3: done

    # PASS 2 -- THE SAME METHOD, AIMED INSIDE (Franz, 2026-10-17:
    # "Once I've erased the leaders on the outside, I then target them on
    # the inside with the same method.")
    #
    # Pass 1 severed every leader at the outer contour, because the
    # crossing is a junction and junctions are never cut. What is left
    # inside is the CONTINUATION of a leader that was just erased outside,
    # so its line is already known -- fit each erased piece and follow it
    # inward. Only isolated ink along that line is erased, so a boundary
    # the line happens to cross still survives the crossing.
    inner = np.zeros_like(ink)
    if inside_pass:
        nr, rlab, rst, _ = cv2.connectedComponentsWithStats(
            remove.astype(np.uint8), 8)
        corr = np.zeros_like(ink)
        for i in range(1, nr):
            if rst[i, cv2.CC_STAT_AREA] < 60:
                continue
            pts = np.column_stack(np.where(rlab == i))[:, ::-1]
            if len(pts) < 20:
                continue
            vx, vy, x0_, y0_ = cv2.fitLine(pts.astype(np.float32),
                                           cv2.DIST_L2, 0, 0.01, 0.01).ravel()
            L = float(max(h, w))
            a = (int(x0_ - vx*L), int(y0_ - vy*L))
            b = (int(x0_ + vx*L), int(y0_ + vy*L))
            cv2.line(corr, a, b, 1, 3)
        local2 = cv2.boxFilter(out.astype(np.float32), -1, (k, k),
                               normalize=False)
        # STRICT here. iso_max is safe OUTSIDE only because the
        # silhouette protects everything inside; reused inside at 75 it
        # took the dome's inner contour, the casing hatching and the
        # spring edges. Inside, "surrounded by white" has to mean what it
        # says: about what a lone 1 px line puts in the window (11-15 at
        # r=5), not three times that.
        iso_in = iso_inside if iso_inside is not None else (2 * iso_r + 1) + 4
        inner = ((corr > 0) & (out > 0) & (local2 <= iso_in)).astype(np.uint8)
        out[inner > 0] = 0

    return out, {"removed": int(remove.sum()),
                 "keptAsBounding": bounding,
                 "removedInside": int(inner.sum()),
                 "removedFrac": round(float(remove.sum()) /
                                      max(int(ink.sum()), 1), 4),
                 "components": len(ids),
                 "silhouetteFrac": round(float(sil.mean()), 4)}


def main(argv):
    if len(argv) < 2:
        print("\n  usage: erase.py <body.png> [out.png]\n")
        return 1
    src = argv[1]
    dst = argv[2] if len(argv) > 2 else os.path.splitext(src)[0] + "-erased.png"
    g = cv2.imread(src, cv2.IMREAD_GRAYSCALE)
    if g is None:
        print("could not read " + src)
        return 1
    ink = (g < 128).astype(np.uint8)
    out, rep = erase(ink)
    cv2.imwrite(dst, ((1 - out) * 255).astype(np.uint8))
    print("  %s" % os.path.basename(src))
    print("  %d components erased, %.1f%% of ink, silhouette %.1f%% of frame"
          % (rep["components"], rep["removedFrac"] * 100,
             rep["silhouetteFrac"] * 100))
    print("  wrote %s" % dst)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
