---
title: TRIAL — the literature method and SAM
type: log
tags:
  - microlearning
  - fcv
  - automation-lab
  - pipeline
updated: 2026-10-17
status: Leader removal now generalises across both figures. SAM roughly doubles the segmentation ceiling. Both measured.
---

# TRIAL — the literature method and SAM

Two results, after a long run of hand-built attempts that each worked on
one figure and destroyed the other.

**The lesson under both of them: stop inventing, and go and look at what is
already known.** Neither result came from a cleverer heuristic. One came
from a 2002 paper, the other from an off-the-shelf model.

---

## 1. Leader removal, and the structural mistake it fixes

`lab/trials/leaders.py`. **Works on both figures, same code, nothing tuned
per figure** — which nothing before it managed.

The method is Fletcher & Kasturi text/graphics separation as refined by
[Tombre et al., *Text/Graphics Separation Revisited*, DAS
2002](https://members.loria.fr/KTombre/tombre-das02.pdf). Two things in it
that were missing here:

**Thresholds come from the image's own component-size histogram** —
`T1 = 1.5 x max(mode, mean)` of bounding-box sizes. Every earlier attempt
used absolute pixel constants. The 657 stencil is 926x1098 and the 667 is
1678x1884, so a constant tuned on one is simply wrong on the other. That
single fact explains every "works here, destroys there" result in this
lab, including the stroke-width thresholds, the isolation radius and the
Hough minimum lengths.

**A leader is identified by what it is ATTACHED TO, not by its shape.** It
is the line that starts at a callout. On these drawings a leader and a yoke
wall are both long, both straight, both one pixel wide — no geometric test
separates them, and six attempts to find one all failed.

### The mistake

This work began by cropping the callout columns away, because
`preprocess.py` does. **That discarded the only unambiguous signal in the
drawing** and left the leader-versus-boundary question to be answered from
geometry alone. Hours went into answering a question that did not need
asking.

### Two refinements the measurements forced

- **Walk from the callout and stop where the leader stops.** Extending each
  line across the frame let it run past its target along whatever was
  collinear — on the 657 that took the dome outline, the casing hatching,
  the spring and the bottom casing: 33.9% of the ink.
- **A callout sits in white space.** Size and shape alone classify 113
  components as text on the 657, where there are about 26 callouts; the
  surplus is drawing detail, and a line attached to one of those is a part
  contour. Local graphics density separates them, with the split taken by
  Otsu rather than a constant — a fixed threshold kept 29 of 113 on the 657
  but only 11 of 81 on the 667, the same absolute-constant failure again.

| | anchors | leaders | ink erased |
|---|---|---|---|
| 657 p.24 Fig 6 | 72 | 24 | 8.4% |
| 667 p.27 Fig 6 | 71 | 76 | 12.2% |

Verified by looking at both: every leader erased, structure intact.

### And the score still falls — which is now informative

0.236 unerased against 0.185 erased. Erasing leaders merges chamber wedges
into one bigger chamber, and a chamber is not a part, so the strict match
gets *worse* as the chambers get cleaner. **The scorer cannot judge leader
removal while the downstream primitive is wrong.** That is a statement
about the primitive, and it is what sent this to SAM.

## 2. SAM roughly doubles the ceiling

`lab/trials/sam_try.py`. SAM ViT-B, CPU, on the leader-removed 657 figure,
scored against the same painting with the same scorer.

| | regions | strict | merged |
|---|---|---|---|
| one-blob floor | 1 | 0.117 | 0.117 |
| best hand-built (enclosed white) | 25 | 0.236 | **0.339** |
| SAM, points_per_side 32 | 76 | 0.266 | 0.528 |
| **SAM, points_per_side 64** | 97 | 0.255 | **0.588** |

**0.339 was not a tuning result, it was an oracle bound** — `merged` already
assigns every region to its best-matching part, so no merging strategy
could ever beat it. SAM clears it by 73%.

Per part, merged: nameplate 0.904, travel-indicator-scale 0.895,
stem-connector 0.839, spring 0.713, valve-stem 0.707, actuator-stem 0.693,
fasteners 0.653, yoke 0.614, spring-seat 0.528, diaphragm-plate 0.508. Ten
of fifteen above 0.5, and **every part gets at least one region** — under
the heuristic, five parts got none at all.

### Why it works where the heuristic structurally could not

The hand-built primitive was "a part is an enclosed white region". In a
sectioned view the cut parts are **hatched**, so that primitive misses
precisely the main castings — measured months of effort ago as
`fasteners 0.009`, `spring-seat 0.011`, `valve-stem 0.007`, zero regions
assigned. SAM segments the castings themselves: yoke walls, hatched casing
sections, spring coils, the nameplate, the travel indicator, cap screws.

### What is left

Strict stays near 0.25 because SAM **over-segments** — the yoke arrives in
15 pieces, the spring in 13. That is the cheap failure: over-segmentation
is fixed by merging, under-segmentation destroys a boundary for good. The
merged column says the boundaries are substantially right.

Weak parts: upper diaphragm casing 0.053, diaphragm 0.041. Those are thin
hatched bands and need a finer grid or a prompt.

## Next

1. Merge SAM's fragments into parts and name them — by looking at the
   labelled overlay against the 667 IOM key and the 657 part list. This is
   the step Franz does by eye and it is now tractable, because the pieces
   are real parts rather than chambers.
2. Try ViT-H, and SAM's `crop_n_layers` for the thin bands.
3. Only then consider whether painting is still needed at all.

Nothing adopted. `preprocess.py`, the painting and the committed masks are
untouched; the checkpoint is kept out of the repo.
